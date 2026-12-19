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
        embeddings = get_embeddings()

        _vectorstore = PineconeVectorStore(
            index=index,
            embedding=embeddings,
            namespace=settings.pinecone_namespace,
        )

    return _vectorstore

def get_retriever():
    return get_vectorstore().as_retriever(
        search_kwargs={"k": settings.top_k}
    )


def add_documents(chunks):
    return get_vectorstore().add_documents(chunks)