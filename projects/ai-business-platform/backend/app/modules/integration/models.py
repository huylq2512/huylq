import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin


class OdooCredential(TimestampMixin, Base):
    """A user's own Odoo login + secret (password or API key), encrypted at rest.

    One row per user. The secret is stored as a Fernet token; the key lives in the environment,
    not in the database, so a database dump alone does not reveal Odoo access.
    """

    __tablename__ = "odoo_credentials"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    odoo_login: Mapped[str] = mapped_column(String(255))
    odoo_uid: Mapped[int] = mapped_column(BigInteger)
    encrypted_secret: Mapped[str] = mapped_column(Text)


class IntegrationLog(Base):
    """One row per call across the Odoo boundary (outbound) or request from Odoo (inbound).

    Stores WHAT happened, how long it took and how it ended, with a correlation id that also
    appears in the application logs. It deliberately stores no payloads, secrets or document
    content.
    """

    __tablename__ = "integration_logs"
    __table_args__ = (
        CheckConstraint("direction IN ('outbound', 'inbound')", name="direction_valid"),
        CheckConstraint("status IN ('success', 'error')", name="status_valid"),
        Index("ix_integration_logs_created_at", "created_at"),
        Index("ix_integration_logs_user_id_created_at", "user_id", "created_at"),
        Index("ix_integration_logs_correlation_id", "correlation_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    system: Mapped[str] = mapped_column(String(20), default="odoo", server_default="odoo")
    direction: Mapped[str] = mapped_column(String(10))
    operation: Mapped[str] = mapped_column(String(150))
    correlation_id: Mapped[str] = mapped_column(String(64))
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL")
    )
    odoo_login: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(10))
    http_status: Mapped[int | None] = mapped_column(Integer)
    error_code: Mapped[str | None] = mapped_column(String(100))
    error_message: Mapped[str | None] = mapped_column(Text)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0)
    attempts: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
