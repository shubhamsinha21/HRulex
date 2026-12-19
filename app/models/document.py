
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class HRDocument(Base):
    __tablename__ = "hr_documents"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'processing', 'indexed', 'failed', 'deleted')",
            name="valid_status",
        ),
        CheckConstraint(
            "visibility IN ('company', 'restricted')",
            name="valid_visibility",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(500), unique=True, nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)

    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)
    visibility: Mapped[str] = mapped_column(String(30), default="company", nullable=False)

    allowed_roles: Mapped[list | None] = mapped_column(JSON)
    allowed_departments: Mapped[list | None] = mapped_column(JSON)

    pinecone_namespace: Mapped[str] = mapped_column(
        String(100),
        default="company-hr-kb",
        nullable=False,
    )

    uploaded_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
