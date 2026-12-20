from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Centralize application configuration.
    Environment variables override defaults for deployment.
    """

    app_name: str = "HRulex - HR Policy Agentic RAG Copilot"
    app_env: str = "development"

    # Database
    database_url: str = (
        "postgresql+psycopg://hrulex_user:local_dev_password"
        "@localhost:5432/hrulex"
    )

    # LLM and search
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"
    tavily_api_key: str = ""

    # Pinecone
    pinecone_api_key: str = ""
    pinecone_index_name: str = "hrulex-kb"
    pinecone_namespace: str = "company-hr-kb-acl-v1"

    # Embeddings and RAG
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    top_k: int = 4
    max_retries: int = 2

    # Legacy setting
    admin_api_key: str = "change-in-prod"

    # Authentication
    session_cookie_name: str = "hrulex_session"
    session_max_age: int = 60 * 60 * 24 * 7
    session_cookie_secure: bool = False
    session_cookie_samesite: str = "lax"

    # Frontend CORS
    cors_origins: list[str] = ["http://localhost:5173"]

    # # Storage
    # audit_db_path: str = str(BASE_DIR / "data" / "audit.db")
    # upload_dir: str = str(BASE_DIR / "uploads")
    # sample_kb_dir: str = str(BASE_DIR / "data" / "sample_kb")
    
    # # Document storage
    # storage_backend: str = "local"
    # spaces_region: str = ""
    # spaces_bucket: str = ""
    # spaces_endpoint: str = ""
    # spaces_access_key: str = ""
    # spaces_secret_key: str = ""
    
    # Document storage
    storage_backend: str = "local"
    s3_region: str = ""
    s3_bucket: str = ""
    s3_endpoint: str = ""
    s3_access_key: str = ""
    s3_secret_key: str = ""

    # Local paths
    audit_db_path: str = str(BASE_DIR / "data" / "audit.db")
    upload_dir: str = str(BASE_DIR / "uploads")
    sample_kb_dir: str = str(BASE_DIR / "data" / "sample_kb")

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
