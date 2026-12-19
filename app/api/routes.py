
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.api.dependencies import get_current_user, require_hr_admin
from app.models import User
from app.rag.workflow import ask
from app.rag.vectorstore import add_documents
from app.services.ingestion import load_file, chunk_documents, SUPPORTED
from app.services.audit import write_audit

router = APIRouter(prefix="/api")

settings = get_settings()

CurrentUser = Annotated[User, Depends(get_current_user)]
HRAdmin = Annotated[User, Depends(require_hr_admin)]


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=3000)


@router.get("/health")
def health():
    """Check application health and service availability."""
    return {"status": "ok", "service": settings.app_name}


@router.post("/chat")
def chat(payload: ChatRequest, current_user: CurrentUser):
    """Process authenticated employee questions through the existing RAG workflow."""
    try:
        result = ask(payload.question)

        write_audit(
            payload.question,
            result["source_used"],
            result.get("trace", []),
        )

        return {
            "answer": result["answer"],
            "source_used": result["source_used"],
            "trace": result.get("trace", []),
            "citations": result.get("citations", []),
            "rewritten_query": result.get("current_query", payload.question),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question.",
        ) from exc


@router.post("/ingest")
async def ingest(
    current_admin: HRAdmin,
    file: UploadFile = File(...),
):
    """Allow HR Admins to upload and index HR knowledge documents."""
    suffix = Path(file.filename or "").suffix.lower()

    if suffix not in SUPPORTED:
        raise HTTPException(
            status_code=400,
            detail=f"Supported: {', '.join(sorted(SUPPORTED))}",
        )

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    filename = Path(file.filename).name
    dest = upload_dir / filename

    try:
        dest.write_bytes(await file.read())

        docs = load_file(dest)
        chunks = chunk_documents(docs)
        ids = add_documents(chunks)

        return {
            "message": "Document indexed",
            "file": dest.name,
            "chunks": len(chunks),
            "ids_created": len(ids),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed.",
        ) from exc

    finally:
        await file.close()
