
from pathlib import Path
from typing import Annotated
from datetime import datetime, timezone
import uuid

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException,
    Depends,
)
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import get_settings
from app.api.dependencies import get_current_user, require_hr_admin
from app.models import User, ChatSession, ChatMessage
from app.rag.workflow import ask
from app.services.ingestion import SUPPORTED, ingest_document
from app.services.audit import write_audit

from app.services.storage import store_upload, cleanup_temp_file


router = APIRouter(prefix="/api")

settings = get_settings()

CurrentUser = Annotated[User, Depends(get_current_user)]
HRAdmin = Annotated[User, Depends(require_hr_admin)]


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=3000)
    session_id: int | None = Field(default=None, gt=0)


@router.get("/health")
def health():
    """Check application health and service availability."""
    return {"status": "ok", "service": settings.app_name}



@router.post("/chat")
def chat(
    payload: ChatRequest,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """Process a question with conversation context and persist the response."""

    try:
        if payload.session_id is not None:
            chat_session = db.scalar(
                select(ChatSession).where(
                    ChatSession.id == payload.session_id,
                    ChatSession.user_id == current_user.id,
                )
            )

            if chat_session is None:
                raise HTTPException(
                    status_code=404,
                    detail="Chat session not found.",
                )
        else:
            chat_session = ChatSession(
                user_id=current_user.id,
                title=payload.question[:100],
            )
            db.add(chat_session)
            db.commit()
            db.refresh(chat_session)

        # Load previous conversation before saving the new question.
        previous_messages = db.scalars(
            select(ChatMessage)
            .where(ChatMessage.session_id == chat_session.id)
            .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
            .limit(10)
        ).all()

        conversation_history = [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in reversed(previous_messages)
        ]

        # Save the current user message.
        user_message = ChatMessage(
            session_id=chat_session.id,
            role="user",
            content=payload.question,
        )
        db.add(user_message)
        db.commit()
        db.refresh(user_message)

        # Run HRULEX with the previous conversation context.
        result = ask(
            question=payload.question,
            user_role=current_user.role,
            user_department=current_user.department,
            conversation_history=conversation_history,
        )

        assistant_message = ChatMessage(
            session_id=chat_session.id,
            role="assistant",
            content=result["answer"],
            source_used=result.get("source_used"),
            citations=result.get("citations", []),
            trace=result.get("trace", []),
        )

        chat_session.updated_at = datetime.now(timezone.utc)

        db.add(assistant_message)
        db.commit()
        db.refresh(assistant_message)

        write_audit(
            payload.question,
            result["source_used"],
            result.get("trace", []),
        )

        return {
            "session_id": chat_session.id,
            "message_id": assistant_message.id,
            "answer": result["answer"],
            "source_used": result.get("source_used"),
            "trace": result.get("trace", []),
            "citations": result.get("citations", []),
            "rewritten_query": result.get(
                "rewritten_query",
                payload.question,
            ),
        }

    except HTTPException:
        raise

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question.",
        ) from exc



@router.get("/chat/sessions")
def list_chat_sessions(
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """List conversations belonging to the authenticated user."""
    sessions = db.scalars(
        select(ChatSession)
        .where(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
    ).all()

    return [
        {
            "id": session.id,
            "title": session.title,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat(),
        }
        for session in sessions
    ]


@router.get("/chat/sessions/{session_id}")
def get_chat_session(
    session_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """Retrieve messages from a conversation owned by the user."""
    chat_session = db.scalar(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.user_id == current_user.id,
        )
    )

    if chat_session is None:
        raise HTTPException(
            status_code=404,
            detail="Chat session not found.",
        )

    messages = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.session_id == chat_session.id)
        .order_by(ChatMessage.created_at.asc())
    ).all()

    return {
        "id": chat_session.id,
        "title": chat_session.title,
        "created_at": chat_session.created_at.isoformat(),
        "updated_at": chat_session.updated_at.isoformat(),
        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "source_used": message.source_used,
                "citations": message.citations or [],
                "trace": message.trace or [],
                "created_at": message.created_at.isoformat(),
            }
            for message in messages
        ],
    }


@router.post("/ingest")
async def ingest(
    current_admin: HRAdmin,
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    visibility: str = Form("company"),
    allowed_roles: str | None = Form(None),
    allowed_departments: str | None = Form(None),
):
    """Upload HR documents and index them with access metadata."""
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

    stored_filename = f"{uuid.uuid4().hex}{suffix}"
    storage_key = f"uploads/{stored_filename}"

    file_path = None

    try:
        file_path = store_upload(
            contents=contents,
            storage_key=storage_key,
            content_type=file.content_type or "application/octet-stream",
        )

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
        if file_path is not None:
            cleanup_temp_file(file_path)
        await file.close()
