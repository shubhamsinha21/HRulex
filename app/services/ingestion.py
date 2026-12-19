from pathlib import Path
from typing import Iterable

from docx import Document as DocxDocument
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sqlalchemy.orm import Session

from app.models import HRDocument


SUPPORTED = {".pdf", ".txt", ".md", ".docx"}

CONTENT_TYPES = {
    ".pdf": "application/pdf",
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def load_file(path: Path) -> list[Document]:
    """Load supported HR documents into LangChain documents."""
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return PyPDFLoader(str(path)).load()

    if suffix in {".txt", ".md"}:
        return TextLoader(str(path), encoding="utf-8").load()

    if suffix == ".docx":
        doc = DocxDocument(str(path))
        text = "\n".join(
            paragraph.text
            for paragraph in doc.paragraphs
            if paragraph.text.strip()
        )
        return [
            Document(
                page_content=text,
                metadata={"source": path.name},
            )
        ]

    raise ValueError(f"Unsupported file type: {suffix}")


def chunk_documents(docs: Iterable[Document]) -> list[Document]:
    """Split loaded documents into overlapping retrieval chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=120,
        add_start_index=True,
    )
    return splitter.split_documents(list(docs))


def ingest_document(
    db: Session,
    path: Path,
    uploaded_by: int,
    storage_key: str,
    visibility: str = "company",
    allowed_roles: list[str] | None = None,
    allowed_departments: list[str] | None = None,
    original_filename: str | None = None,
) -> HRDocument:
    """Save a document record and index its chunks with access metadata."""
    from app.rag.vectorstore import add_documents, ensure_index
    from app.core.config import get_settings

    if not path.is_file():
        raise FileNotFoundError(f"Document file not found: {path}")

    suffix = path.suffix.lower()

    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {suffix}")

    if visibility not in {"company", "restricted"}:
        raise ValueError("Visibility must be company or restricted")

    roles = allowed_roles or []
    departments = allowed_departments or []
    

    if visibility == "restricted" and not roles and not departments:
        raise ValueError(
            "Restricted documents require at least one role or department rule"
        )

    existing = db.query(HRDocument).filter(
        HRDocument.storage_key == storage_key
    ).first()

    if existing:
        raise ValueError("A document with this storage key already exists")

    document = HRDocument(
        original_filename=original_filename or path.name,
        storage_key=storage_key,
        content_type=CONTENT_TYPES[suffix],
        size_bytes=path.stat().st_size,
        status="processing",
        visibility=visibility,
        allowed_roles=roles or None,
        allowed_departments=departments or None,
        pinecone_namespace=get_settings().pinecone_namespace,
        uploaded_by=uploaded_by,
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    try:
        docs = load_file(path)

        for item in docs:
            item.metadata["source"] = original_filename or path.name

        chunks = chunk_documents(docs)

        if not chunks:
            raise ValueError("The document contains no extractable text")

        add_documents(
            chunks=chunks,
            document_id=document.id,
            visibility=visibility,
            allowed_roles=roles,
            allowed_departments=departments,
        )

        document.status = "indexed"
        db.commit()
        db.refresh(document)

        return document

    except Exception:
        db.rollback()

        # Remove any partial vectors if indexing failed.
        try:
            settings = get_settings()
            index = ensure_index()
            index.delete(
                filter={"document_id": {"$eq": str(document.id)}},
                namespace=settings.pinecone_namespace,
            )
        except Exception:
            pass

        failed_document = db.get(HRDocument, document.id)

        if failed_document:
            failed_document.status = "failed"
            db.commit()

        raise