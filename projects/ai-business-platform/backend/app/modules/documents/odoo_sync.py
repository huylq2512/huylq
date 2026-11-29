"""Synchronisation of Odoo attachments into the platform's document store (source = 'odoo').

Access control is NOT copied from Odoo. These documents have no owner here; at question time the
user's own Odoo credentials decide whether they may see them (see ai/rag/retrieval.py).
"""

import hashlib
import logging
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.rag.service import IndexingService
from app.core.storage import LocalFileStorage
from app.modules.documents.models import Document
from app.modules.documents.validation import validate_upload

logger = logging.getLogger(__name__)
SOURCE_MODEL = "ir.attachment"


class OdooDocumentSync:
    def __init__(self, session: AsyncSession, storage: LocalFileStorage) -> None:
        self._session = session
        self._storage = storage

    async def _live(self, attachment_id: int) -> Document | None:
        stmt = select(Document).where(
            Document.source == "odoo", Document.source_model == SOURCE_MODEL,
            Document.source_id == attachment_id, Document.deleted_at.is_(None),
        )  # fmt: skip
        return (await self._session.execute(stmt)).scalar_one_or_none()

    async def upsert(
        self, *, attachment_id: int, name: str, data: bytes, checksum: str | None,
        write_date: datetime | None, res_model: str | None, res_id: int | None,
    ) -> tuple[Document, str]:  # fmt: skip
        """Create or update the mirror of an attachment. Returns (document, 'queued'|'unchanged')."""
        filename, mime, suffix = validate_upload(name, data)
        existing = await self._live(attachment_id)
        digest = hashlib.sha256(data).hexdigest()
        if existing is not None and existing.sha256 == digest and existing.processing_status == "ready":
            return existing, "unchanged"  # same bytes already indexed: no re-indexing
        path = await self._storage.save(data, suffix)
        if existing is None:
            existing = Document(
                owner_id=None, original_filename=filename, mime_type=mime, size_bytes=len(data), sha256=digest,
                storage_path=path, visibility="private", source="odoo", source_model=SOURCE_MODEL,
                source_id=attachment_id, roles=[],
            )  # fmt: skip
            self._session.add(existing)
        else:
            old_path = existing.storage_path
            existing.original_filename, existing.mime_type, existing.size_bytes = filename, mime, len(data)
            existing.sha256, existing.storage_path = digest, path
            await self._storage.delete(old_path)
        existing.source_checksum = checksum
        existing.source_write_date = write_date
        existing.source_res_model, existing.source_res_id = res_model, res_id
        existing.processing_status = "uploaded"
        existing.processing_error = None
        await self._session.commit()
        return existing, "queued"

    async def delete(self, attachment_id: int) -> bool:
        document = await self._live(attachment_id)
        if document is None:
            return False
        document.deleted_at = datetime.now(UTC)
        await IndexingService.remove_chunks(self._session, document.id)
        await self._session.commit()
        return True
