import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.modules.documents.models import Document

Visibility = Literal["private", "role", "company"]


class DocumentRead(BaseModel):
    id: uuid.UUID
    owner_id: uuid.UUID | None
    filename: str
    mime_type: str
    size_bytes: int
    sha256: str
    category: str | None
    visibility: Visibility
    roles: list[str]
    source: str
    processing_status: str
    processing_error: str | None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_document(cls, doc: Document) -> "DocumentRead":
        return cls(
            id=doc.id,
            owner_id=doc.owner_id,
            filename=doc.original_filename,
            mime_type=doc.mime_type,
            size_bytes=doc.size_bytes,
            sha256=doc.sha256,
            category=doc.category,
            visibility=doc.visibility,  # type: ignore[arg-type]
            roles=[r.name for r in doc.roles],
            source=doc.source,
            processing_status=doc.processing_status,
            processing_error=doc.processing_error,
            created_at=doc.created_at,
            updated_at=doc.updated_at,
        )


class DocumentList(BaseModel):
    items: list[DocumentRead]
    total: int
    limit: int
    offset: int


class UpdateDocumentRequest(BaseModel):
    """Partial update: only the fields that are present are changed."""

    category: str | None = Field(default=None, max_length=50)
    visibility: Visibility | None = None
    # Required (non-empty) when visibility is, or becomes, 'role'.
    roles: list[str] | None = Field(default=None, max_length=20)
