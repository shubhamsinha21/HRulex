
from pathlib import Path
from typing import Annotated
import uuid

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from pydantic import BaseModel, Field

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.core.config import get_settings
from app.api.dependencies import get_current_user, require_hr_admin
from app.models import User
from app.rag.workflow import ask
from app.rag.vectorstore import add_documents
from app.services.ingestion import load_file, chunk_documents, SUPPORTED, ingest_document
from app.services.audit import write_audit

router = APIRouter(prefix="/api")

settings = get_settings()

CurrentUser = Annotated[User, Depends(get_current_user)]
HRAdmin = Annotated[User, Depends(require_hr_admin)]


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=3000)

"""Upload HR documents and index them with role-based access metadata."""

@router.get("/health")
def health():
    """Check application health and service availability."""
    return {"status": "ok", "service": settings.app_name}


@router.post("/chat")
def chat(payload: ChatRequest, current_user: CurrentUser):
    """Process authenticated employee questions through the existing RAG workflow."""
    try:
        result = ask(
            payload.question,
            user_role=current_user.role,
            user_department=current_user.department,
        )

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
    current_admin: User = Depends(require_hr_admin),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    visibility: str = Form("company"),
    allowed_roles: str | None = Form(None),
    allowed_departments: str | None = Form(None),
):
    original_filename = Path(file.filename or "").name

    if not original_filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    suffix = Path(original_filename).suffix.lower()

    if suffix not in SUPPORTED:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Supported: {', '.join(sorted(SUPPORTED))}",
        )

    if visibility not in {"company", "restricted"}:
        raise HTTPException(
            status_code=400,
            detail="Visibility must be company or restricted.",
        )

    roles = [
        value.strip()
        for value in (allowed_roles or "").split(",")
        if value.strip()
    ]

    departments = [
        value.strip()
        for value in (allowed_departments or "").split(",")
        if value.strip()
    ]

    if any(role not in {"employee", "hr_admin"} for role in roles):
        raise HTTPException(
            status_code=400,
            detail="Allowed roles must be employee or hr_admin.",
        )

    if visibility == "restricted" and not roles and not departments:
        raise HTTPException(
            status_code=400,
            detail="Restricted documents need at least one role or department rule.",
        )

    max_size = 10 * 1024 * 1024
    contents = await file.read(max_size + 1)

    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(contents) > max_size:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB upload limit.",
        )

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4().hex}{suffix}"
    file_path = upload_dir / stored_filename
    storage_key = f"uploads/{stored_filename}"

    try:
        file_path.write_bytes(contents)

        document = ingest_document(
            db=db,
            path=file_path,
            uploaded_by=current_admin.id,
            storage_key=storage_key,
            visibility=visibility,
            allowed_roles=roles,
            allowed_departments=departments,
            original_filename=original_filename,
        )

        return {
            "message": "Document indexed successfully.",
            "document_id": document.id,
            "filename": document.original_filename,
            "status": document.status,
            "visibility": document.visibility,
            "allowed_roles": document.allowed_roles,
            "allowed_departments": document.allowed_departments,
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed. Check the server logs.",
        ) from exc

    finally:
        await file.close()