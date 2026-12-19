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

