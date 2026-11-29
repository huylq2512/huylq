"""Invoice extraction workflow: upload -> AI extraction -> validation -> human review -> confirm.

The AI result is NEVER trusted: it is normalised (field-status rules), checked by plain code
(arithmetic, dates, required fields) and held in `needs_review` until a human confirms it.
Confirming requires that no blocking validation error remains.

Extraction runs in the background (an asyncio task with its own DB session) so HTTP requests
return immediately; status is polled. Interrupted work is re-queued at startup.
"""

import asyncio
import logging
import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ai.extraction.content import extract_content
from app.ai.extraction.models import DocumentExtraction
from app.ai.extraction.prompts import INVOICE_INSTRUCTIONS, INVOICE_PROMPT_VERSION, REPAIR_SUFFIX
from app.ai.extraction.schemas import InvoiceExtraction, normalize
from app.ai.extraction.validation import Issue, has_blocking_issues, validate_invoice
from app.ai.monitoring.service import AIMonitor
from app.ai.providers.base import (
    AIBadOutput,
    AIProvider,
    AIProviderNotConfigured,
    AIProviderTimeout,
    AIProviderUnavailable,
    AIRateLimited,
)
from app.core.exceptions import AppError, ConflictError, NotFoundError, ValidationFailedError
from app.core.storage import LocalFileStorage
from app.modules.documents.models import Document

logger = logging.getLogger(__name__)

_TRANSIENT = (AIProviderTimeout, AIRateLimited, AIProviderUnavailable)
OnFinished = Callable[[DocumentExtraction], Awaitable[None]]


class ExtractionService:
    def __init__(
        self,
        *,
        session_factory: async_sessionmaker[AsyncSession],
        storage: LocalFileStorage,
        provider: AIProvider,
        monitor: AIMonitor,
        max_retries: int = 2,
        backoff_seconds: float = 1.0,
        on_finished: OnFinished | None = None,
    ) -> None:
        self._factory = session_factory
        self._storage = storage
        self._provider = provider
        self._monitor = monitor
        self._max_retries = max_retries
        self._backoff = backoff_seconds
        self._on_finished = on_finished
        self._tasks: set[asyncio.Task[None]] = set()

    # --- creation / scheduling -----------------------------------------------------------

    async def create(
        self,
        session: AsyncSession,
        *,
        document_id: uuid.UUID,
        requested_by: uuid.UUID | None,
        origin: str = "api",
        idempotency_key: str | None = None,
        odoo_login: str | None = None,
        odoo_model: str | None = None,
        odoo_res_id: int | None = None,
        odoo_attachment_id: int | None = None,
        callback_url: str | None = None,
    ) -> tuple[DocumentExtraction, bool]:
        """Create a pending extraction. Returns (extraction, created). With an idempotency key
        that was already used, returns the ORIGINAL extraction and created=False."""
        if idempotency_key:
            existing = await self.find_by_key(session, idempotency_key)
            if existing:
                return existing, False
        extraction = DocumentExtraction(
            document_id=document_id,
            requested_by=requested_by,
            origin=origin,
            idempotency_key=idempotency_key,
            odoo_login=odoo_login,
            odoo_model=odoo_model,
            odoo_res_id=odoo_res_id,
            odoo_attachment_id=odoo_attachment_id,
            callback_url=callback_url,
        )
        session.add(extraction)
        try:
            await session.commit()
        except IntegrityError:
            await session.rollback()
            existing = await self.find_by_key(session, idempotency_key) if idempotency_key else None
            if existing is None:
                raise
            return existing, False
        return extraction, True

    @staticmethod
    async def find_by_key(session: AsyncSession, key: str) -> DocumentExtraction | None:
        stmt = select(DocumentExtraction).where(DocumentExtraction.idempotency_key == key)
        return (await session.execute(stmt)).scalar_one_or_none()

    def schedule(self, extraction_id: uuid.UUID, request_id: str, user_id: uuid.UUID | None) -> None:
        task = asyncio.create_task(self.run(extraction_id, request_id, user_id))
        self._tasks.add(task)  # keep a reference, otherwise the task may be garbage collected
        task.add_done_callback(self._tasks.discard)

    async def wait_idle(self) -> None:
        """For tests and graceful shutdown: wait for running extractions."""
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)

    async def requeue_interrupted(self) -> int:
        """At startup: work that was pending/processing when the process died is started again."""
        async with self._factory() as session:
            stmt = select(DocumentExtraction.id, DocumentExtraction.requested_by).where(
                DocumentExtraction.status.in_(("pending", "processing"))
            )
            rows = (await session.execute(stmt)).all()
        for extraction_id, user_id in rows:
            self.schedule(extraction_id, f"requeue-{extraction_id.hex[:8]}", user_id)
        return len(rows)

    # --- the background job --------------------------------------------------------------

    async def run(self, extraction_id: uuid.UUID, request_id: str, user_id: uuid.UUID | None) -> None:
        try:
            await self._run(extraction_id, request_id, user_id)
        except Exception:  # last line of defence: a background task must never die silently
            logger.exception("extraction_crashed", extra={"extraction_id": str(extraction_id)})
            await self._fail(extraction_id, "Unexpected internal error")

    async def _run(self, extraction_id: uuid.UUID, request_id: str, user_id: uuid.UUID | None) -> None:
        async with self._factory() as session:
            extraction = await session.get(DocumentExtraction, extraction_id)
            if extraction is None or extraction.status not in ("pending", "processing"):
                return
            document = (
                await session.get(Document, extraction.document_id) if extraction.document_id else None
            )
            if document is None:
                await self._fail(extraction_id, "The document no longer exists")
                return
            extraction.status = "processing"
            extraction.attempts += 1
            await session.commit()
            path, mime = self._storage.resolve(document.storage_path), document.mime_type

        try:
            content = await asyncio.to_thread(extract_content, path, mime)
        except Exception:
            logger.warning("extraction_unreadable_document", extra={"extraction_id": str(extraction_id)})
            await self._fail(extraction_id, "The document could not be read")
            return
        if not content.text.strip() and not content.images:
            await self._fail(extraction_id, "No text or image could be read from the document")
            return

        try:
            async with self._monitor.execution("extraction", user_id, request_id) as run:
                parsed, model = await self._call_model(content, run)
        except AppError as exc:  # typed provider failures: show the safe message, not a trace
            await self._fail(extraction_id, exc.message)
            return

        normalize(parsed)
        issues = validate_invoice(parsed)
        await self._finish(extraction_id, parsed, issues, model)

    async def _call_model(self, content: Any, run: Any) -> tuple[InvoiceExtraction, str]:
        instructions = INVOICE_INSTRUCTIONS
        repaired = False
        transient_failures = 0
        while True:
            try:
                result = await self._provider.extract_structured(
                    schema=InvoiceExtraction,
                    instructions=instructions,
                    text=content.text or None,
                    images=content.images,
                )
                await run.add_usage(result.usage)
                return result.parsed, result.usage.model
            except _TRANSIENT as exc:
                transient_failures += 1
                if isinstance(exc, AIProviderNotConfigured) or transient_failures > self._max_retries:
                    raise
                await asyncio.sleep(self._backoff * 2 ** (transient_failures - 1))
            except (AIBadOutput, ValidationError) as exc:
                if repaired:
                    raise AIBadOutput("The AI did not return usable data") from exc
                repaired = True  # one repair attempt, telling the model what was wrong
                problem = exc.message if isinstance(exc, AIBadOutput) else "it did not match the schema"
                instructions = INVOICE_INSTRUCTIONS + REPAIR_SUFFIX.format(problem=problem)

    async def _finish(
        self, extraction_id: uuid.UUID, parsed: InvoiceExtraction, issues: list[Issue], model: str
    ) -> None:
        async with self._factory() as session:
            extraction = await session.get(DocumentExtraction, extraction_id)
            if extraction is None:
                return
            extraction.status = "needs_review"
            extraction.result = parsed.model_dump(mode="json")
            extraction.issues = [i.to_dict() for i in issues]
            extraction.model = model
            extraction.prompt_version = INVOICE_PROMPT_VERSION
            extraction.error = None
            await session.commit()
            await self._notify(extraction)

    async def _fail(self, extraction_id: uuid.UUID, message: str) -> None:
        async with self._factory() as session:
            extraction = await session.get(DocumentExtraction, extraction_id)
            if extraction is None:
                return
            extraction.status = "failed"
            extraction.error = message[:500]
            await session.commit()
            await self._notify(extraction)

    async def _notify(self, extraction: DocumentExtraction) -> None:
        if self._on_finished is None:
            return
        try:
            await self._on_finished(extraction)
        except Exception:  # a failing webhook must not undo a finished extraction
            logger.exception("extraction_callback_failed", extra={"extraction_id": str(extraction.id)})

    # --- human review --------------------------------------------------------------------

    @staticmethod
    async def confirm(
        session: AsyncSession, extraction: DocumentExtraction, data: InvoiceExtraction, user_id: uuid.UUID
    ) -> list[Issue]:
        """Store the human-reviewed data. Refuses while a blocking validation error remains."""
        if extraction.status != "needs_review":
            raise ConflictError(f"Only extractions awaiting review can be confirmed (status: {extraction.status})")
        normalize(data)
        issues = validate_invoice(data)
        if has_blocking_issues(issues):
            raise ValidationFailedError(
                "The data still has errors", details={"issues": [i.to_dict() for i in issues]}
            )
        extraction.confirmed_data = data.model_dump(mode="json")
        extraction.issues = [i.to_dict() for i in issues]
        extraction.status = "confirmed"
        extraction.confirmed_by = user_id
        extraction.confirmed_at = datetime.now(UTC)
        await session.commit()
        return issues

    @staticmethod
    async def reject(session: AsyncSession, extraction: DocumentExtraction) -> None:
        if extraction.status not in ("needs_review", "failed"):
            raise ConflictError(f"Cannot reject an extraction in status {extraction.status}")
        extraction.status = "rejected"
        await session.commit()

    @staticmethod
    async def get(session: AsyncSession, extraction_id: uuid.UUID) -> DocumentExtraction:
        extraction = await session.get(DocumentExtraction, extraction_id)
        if extraction is None:
            raise NotFoundError("Extraction not found")
        return extraction
