import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
    Text,
    Uuid,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin
from app.modules.auth.models import Role

VISIBILITY_VALUES = ("private", "role", "company")
SOURCE_VALUES = ("local", "odoo")
STATUS_VALUES = ("uploaded", "processing", "ready", "failed")

# Which roles may read a document whose visibility is 'role'.
document_roles = Table(
    "document_roles",
    Base.metadata,
    Column("document_id", Uuid, ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Index("ix_document_roles_role_id", "role_id"),
)


class Document(TimestampMixin, Base):
    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint(
            "visibility IN ('private', 'role', 'company')", name="visibility_valid"
        ),
        CheckConstraint("source IN ('local', 'odoo')", name="source_valid"),
        CheckConstraint(
            "processing_status IN ('uploaded', 'processing', 'ready', 'failed')",
            name="status_valid",
        ),
        CheckConstraint("size_bytes >= 0", name="size_non_negative"),
        # The same owner cannot keep two live copies of the same bytes.
        Index(
            "uq_documents_owner_sha256_live",
            "owner_id",
            "sha256",
            unique=True,
            postgresql_where=text("deleted_at IS NULL AND owner_id IS NOT NULL"),
        ),
        # One live row per Odoo attachment.
        Index(
            "uq_documents_odoo_attachment_live",
            "source_model",
            "source_id",
            unique=True,
            postgresql_where=text("source = 'odoo' AND deleted_at IS NULL"),
        ),
        Index("ix_documents_owner_id_created_at", "owner_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    # NULL for documents synchronised from Odoo (their access is decided by Odoo).
    owner_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL")
    )
    original_filename: Mapped[str] = mapped_column(String(255))
    mime_type: Mapped[str] = mapped_column(String(100))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    sha256: Mapped[str] = mapped_column(String(64))
    storage_path: Mapped[str] = mapped_column(String(500))
    category: Mapped[str | None] = mapped_column(String(50))
    visibility: Mapped[str] = mapped_column(String(10), default="private", server_default="private")
    source: Mapped[str] = mapped_column(String(10), default="local", server_default="local")
    source_model: Mapped[str | None] = mapped_column(String(100))  # e.g. ir.attachment
    source_id: Mapped[int | None] = mapped_column(BigInteger)
    source_checksum: Mapped[str | None] = mapped_column(String(64))
    source_write_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source_res_model: Mapped[str | None] = mapped_column(String(100))
    source_res_id: Mapped[int | None] = mapped_column(BigInteger)
    processing_status: Mapped[str] = mapped_column(
        String(12), default="uploaded", server_default="uploaded"
    )
    processing_error: Mapped[str | None] = mapped_column(Text)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    roles: Mapped[list[Role]] = relationship(
        secondary=document_roles, lazy="selectin", order_by="Role.name"
    )
