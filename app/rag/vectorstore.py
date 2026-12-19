import time

from pinecone import Pinecone, ServerlessSpec
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore

from app.core.config import get_settings

settings = get_settings()

_embeddings = None
_vectorstore = None

EMBEDDING_DIMENSIONS = {
    "all-minilm-l6-v2": 384,
}


def get_embedding_dimension(model_name: str | None = None) -> int:
    name = (model_name or settings.embedding_model or "").strip().lower()

    if not name:
        raise RuntimeError("Embedding model is not configured")

    for model, dimension in EMBEDDING_DIMENSIONS.items():
        if model in name:
            return dimension

    raise ValueError(f"Unsupported embedding model: {model_name}")


def get_embeddings():
    """Initialize and cache the HuggingFace embedding model."""
    global _embeddings

    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model
        )

    return _embeddings


def ensure_index():
    """Connect to Pinecone and ensure the configured index exists."""
    if not settings.pinecone_api_key:
        raise RuntimeError("PINECONE_API_KEY is missing")

    desired_dimension = get_embedding_dimension()

    pc = Pinecone(api_key=settings.pinecone_api_key)
    index_names = pc.list_indexes().names()

    if settings.pinecone_index_name in index_names:
        index_info = pc.describe_index(settings.pinecone_index_name)

        if index_info.dimension != desired_dimension:
            raise RuntimeError(
                f"Pinecone index dimension mismatch. "
                f"Existing: {index_info.dimension}, "
                f"Required: {desired_dimension}. "
                "Use a new index or the correct embedding model."
            )
    else:
        pc.create_index(
            name=settings.pinecone_index_name,
            dimension=desired_dimension,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1",
            ),
        )

        while not pc.describe_index(
            settings.pinecone_index_name
        ).status["ready"]:
            time.sleep(1)

    return pc.Index(settings.pinecone_index_name)


def get_vectorstore():
    global _vectorstore

    if _vectorstore is None:
        index = ensure_index()

        _vectorstore = PineconeVectorStore(
            index=index,
            embedding=get_embeddings(),
            namespace=settings.pinecone_namespace,
        )

    return _vectorstore


def build_access_filter(
    user_role: str,
    user_department: str | None,
) -> dict:
    """Build a Pinecone metadata filter for the authenticated user."""
    indexed_filter = {"status": {"$eq": "indexed"}}

    if user_role == "hr_admin":
        return indexed_filter

    restricted_conditions = [
        {"visibility": {"$eq": "restricted"}}
    ]

    # A configured role restriction must match the user's role.
    # A configured department restriction must also match.
    # Both restrictions are enforced when both are configured.
    access_conditions = []

    if user_role:
        access_conditions.append(
            {"allowed_roles": {"$in": [user_role]}}
        )

    if user_department:
        access_conditions.append(
            {"allowed_departments": {"$in": [user_department]}}
        )

    # Restricted documents without explicit access rules are denied.
    if not access_conditions:
        restricted_conditions.append(
            {"document_id": {"$eq": "__no_access__"}}
        )
    else:
        restricted_conditions.extend(access_conditions)

    return {
        "$and": [
            indexed_filter,
            {
                "$or": [
                    {"visibility": {"$eq": "company"}},
                    {"$and": restricted_conditions},
                ]
            },
        ]
    }


def get_retriever(
    user_role: str,
    user_department: str | None = None,
):
    """Return a retriever restricted to the user's document permissions."""
    access_filter = build_access_filter(
        user_role=user_role,
        user_department=user_department,
    )

    return get_vectorstore().as_retriever(
        search_kwargs={
            "k": settings.top_k,
            "filter": access_filter,
        }
    )


def add_documents(
    chunks,
    document_id: int,
    visibility: str,
    allowed_roles: list[str] | None = None,
    allowed_departments: list[str] | None = None,
):
    """Index document chunks with their document-level access metadata."""
    if visibility not in {"company", "restricted"}:
        raise ValueError("Invalid document visibility")

    roles = allowed_roles or []
    departments = allowed_departments or []

    if visibility == "restricted" and not roles and not departments:
        raise ValueError(
            "Restricted documents must define at least one access rule"
        )

    prepared_chunks = []

    for chunk in chunks:
        metadata = dict(chunk.metadata)

        metadata.update({
            "document_id": str(document_id),
            "visibility": visibility,
            "status": "indexed",
        })

        if roles:
            metadata["allowed_roles"] = roles
        else:
            metadata.pop("allowed_roles", None)

        if departments:
            metadata["allowed_departments"] = departments
        else:
            metadata.pop("allowed_departments", None)

        prepared_chunks.append(
            chunk.model_copy(update={"metadata": metadata})
        )

    if not prepared_chunks:
        raise ValueError("No document chunks available for indexing")

    return get_vectorstore().add_documents(prepared_chunks)