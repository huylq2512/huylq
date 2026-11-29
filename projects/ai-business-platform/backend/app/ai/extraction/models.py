import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text, Uuid
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin

STATUSES = ("pending", "processing", "needs_review", "confirmed", "rejected", "failed")


class DocumentExtraction(TimestampMixin, Base):
    __tablename__ = "document_extractions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'processing', 'needs_review', 'confirmed', 'rejected', 'failed')",
            name="status_valid",
        ),
        CheckConstraint("origin IN ('api', 'odoo')", name="origin_valid"),
        Index("ix_document_extractions_user_id_created_at", "requested_by", "created_at"),
        Index("ix_document_extractions_status", "status"),
        # One extraction per idempotency key (retried Odoo requests return the original).
        Index(
            "uq_document_extractions_idempotency_key",
            "idempotency_key",
            unique=True,
            postgresql_where="idempotency_key IS NOT NULL",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("documents.id", ondelete="SET NULL"))
    requested_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"))
    origin: Mapped[str] = mapped_column(String(10), default="api")
    odoo_login: Mapped[str | None] = mapped_column(String(255))
    odoo_model: Mapped[str | None] = mapped_column(String(100))
    odoo_res_id: Mapped[int | None] = mapped_column(BigInteger)
    odoo_attachment_id: Mapped[int | None] = mapped_column(BigInteger)
    callback_url: Mapped[str | None] = mapped_column(Text)
    idempotency_key: Mapped[str | None] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(15), default="pending", server_default="pending")
    result: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    issues: Mapped[list[dict[str, str]] | None] = mapped_column(JSONB)
    confirmed_data: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    error: Mapped[str | None] = mapped_column(Text)
    model: Mapped[str | None] = mapped_column(String(100))
    prompt_version: Mapped[str | None] = mapped_column(String(30))
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    confirmed_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"))
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
