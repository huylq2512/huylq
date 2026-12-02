"""Endpoints called BY Odoo (the addon). Authentication is the HMAC signature, not a user login.

See docs/03-odoo-fastapi-contract.md. Every request is logged (inbound) with its request id.
"""

import hashlib
import logging
import time
import uuid
from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, Form, Header, Request, UploadFile, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.extraction.models import DocumentExtraction
from app.ai.agents.odoo_chat import DiscussTurnRequest, discuss_turn
from app.ai.extraction.service import ExtractionService
from app.ai.rag.service import IndexingService
from app.api.dependencies import (
    get_app_settings,
    get_extraction_service,
    get_indexing_service,
    get_session,
    get_storage,
)
from app.api.routes.documents import read_limited
from app.config import Settings
from app.core.exceptions import BadRequestError, NotFoundError, ServiceUnavailableError, UnauthorizedError
from app.core.storage import LocalFileStorage
from app.integrations.odoo.callbacks import callback_allowed, origin_of
from app.integrations.odoo.signing import verify_signature
from app.modules.documents.odoo_sync import OdooDocumentSync
from app.modules.documents.validation import validate_upload
from app.modules.integration.models import IntegrationLog
from app.modules.documents.models import Document

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/odoo-integration", tags=["odoo-inbound"])


class OdooCall(BaseModel):
    request_id: str
    odoo_login: str | None
    odoo_db: str | None


async def verify_odoo_request(
    request: Request,
    settings: Settings = Depends(get_app_settings),
    session: AsyncSession = Depends(get_session),
    x_request_id: Annotated[str | None, Header()] = None,
    x_timestamp: Annotated[str | None, Header()] = None,
    x_signature: Annotated[str | None, Header()] = None,
    x_odoo_login: Annotated[str | None, Header()] = None,
    x_odoo_db: Annotated[str | None, Header()] = None,
) -> OdooCall:
    secret = settings.odoo_integration_shared_secret
    if not secret:
        raise ServiceUnavailableError("The Odoo integration secret is not configured")
    if not (x_request_id and x_timestamp and x_signature):
        raise UnauthorizedError("Missing signature headers")
    body: bytes = getattr(request.state, "raw_body", b"")  # captured by RawBodyMiddleware
    started = time.perf_counter()
    valid = verify_signature(
        secret, timestamp=x_timestamp, request_id=x_request_id, method=request.method,
        path=request.url.path, body=body, signature=x_signature,
    )  # fmt: skip
    if not valid:
        session.add(IntegrationLog(
            direction="inbound", operation=f"{request.method} {request.url.path}"[:150], correlation_id=x_request_id[:64],
            odoo_login=x_odoo_login, status="error", http_status=401, error_code="bad_signature",
            duration_ms=int((time.perf_counter() - started) * 1000),
        ))  # fmt: skip
        await session.commit()
        raise UnauthorizedError("Invalid signature")  # same message for wrong secret and stale timestamp
    request.state.odoo_request_id = x_request_id
    return OdooCall(request_id=x_request_id, odoo_login=x_odoo_login, odoo_db=x_odoo_db)


async def _log(session: AsyncSession, call: OdooCall, operation: str, started: float, http_status: int = 200) -> None:
    session.add(IntegrationLog(
        direction="inbound", operation=operation, correlation_id=call.request_id[:64], odoo_login=call.odoo_login,
        status="success", http_status=http_status, duration_ms=int((time.perf_counter() - started) * 1000),
    ))  # fmt: skip
    await session.commit()


def _allowed_origins(settings: Settings) -> set[str]:
    origins = {o.lower() for o in settings.odoo_callback_allowed_origins}
    if settings.odoo_url:
        origins.add(origin_of(settings.odoo_url))
    return origins


class ExtractionAccepted(BaseModel):
    extraction_id: uuid.UUID
    status: str


class ExtractionState(BaseModel):
    extraction_id: uuid.UUID
    status: str
    result: dict[str, Any] | None
    issues: list[dict[str, str]]
    error: str | None


@router.get("/ping")
async def ping(call: OdooCall = Depends(verify_odoo_request)) -> dict[str, str]:
    return {"status": "ok", "contract": "1"}


@router.post("/chat/turn")
async def chat_turn(
    request: Request,
    payload: Annotated[str, Form(max_length=200_000)],
    call: OdooCall = Depends(verify_odoo_request),
    session: AsyncSession = Depends(get_session),
):
    """A signed Discuss turn. Odoo executes the read-only tools under the sender's ACLs."""
    from pydantic import ValidationError

    try:
        data = DiscussTurnRequest.model_validate_json(payload)
    except ValidationError:
        raise BadRequestError("Invalid Discuss chat payload") from None
    started = time.perf_counter()
    async with request.app.state.odoo_chat_monitor.execution("odoo_chat", None, call.request_id) as run:
        result, usage = await discuss_turn(request.app.state.odoo_chat_provider, data.items, data.allowed_tools)
        await run.add_usage(usage)
    await _log(session, call, "POST chat/turn", started)
    return result


@router.post("/extractions", response_model=ExtractionAccepted, status_code=status.HTTP_202_ACCEPTED)
async def start_extraction(
    request: Request,
    file: Annotated[UploadFile, File()],
    odoo_model: Annotated[str, Form(max_length=100)],
    odoo_res_id: Annotated[int, Form()],
    odoo_attachment_id: Annotated[int, Form()],
    callback_url: Annotated[str | None, Form(max_length=500)] = None,
    call: OdooCall = Depends(verify_odoo_request),
    settings: Settings = Depends(get_app_settings),
    session: AsyncSession = Depends(get_session),
    storage: LocalFileStorage = Depends(get_storage),
    service: ExtractionService = Depends(get_extraction_service),
):
    started = time.perf_counter()
    existing = await service.find_by_key(session, call.request_id)
    if existing is not None:  # a retried request: answer with the original, create nothing
        await _log(session, call, "POST extractions (replay)", started, 202)
        return ExtractionAccepted(extraction_id=existing.id, status=existing.status)

    if callback_url and not callback_allowed(callback_url, _allowed_origins(settings)):
        raise BadRequestError("callback_url is not an allowed Odoo origin")
    data = await read_limited(file, settings.max_upload_bytes)
    name, mime, suffix = validate_upload(file.filename, data)
    if mime not in {"application/pdf", "image/png", "image/jpeg"}:
        raise BadRequestError("Only PDF and image invoices can be extracted")

    document = Document(
        owner_id=None, original_filename=name, mime_type=mime, size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(), storage_path=await storage.save(data, suffix),
        visibility="private", source="local", roles=[],
        source_res_model=odoo_model, source_res_id=odoo_res_id,
    )  # fmt: skip
    # source="local" with no owner: nobody can list it. Extractions are per request; the KB
    # mirror (documents/sync, source="odoo") is what owns an attachment id.
    session.add(document)
    await session.flush()
    extraction, created = await service.create(
        session, document_id=document.id, requested_by=None, origin="odoo", idempotency_key=call.request_id,
        odoo_login=call.odoo_login, odoo_model=odoo_model, odoo_res_id=odoo_res_id,
        odoo_attachment_id=odoo_attachment_id, callback_url=callback_url,
    )  # fmt: skip
    if created:
        service.schedule(extraction.id, call.request_id, None)
    await _log(session, call, "POST extractions", started, 202)
    return ExtractionAccepted(extraction_id=extraction.id, status=extraction.status)


@router.get("/extractions/{extraction_id}", response_model=ExtractionState)
async def get_extraction(
    extraction_id: uuid.UUID,
    call: OdooCall = Depends(verify_odoo_request),
    session: AsyncSession = Depends(get_session),
):
    started = time.perf_counter()
    extraction = await session.get(DocumentExtraction, extraction_id)
    if extraction is None or extraction.origin != "odoo":
        raise NotFoundError("Extraction not found")
    await _log(session, call, "GET extractions", started)
    return ExtractionState(
        extraction_id=extraction.id, status=extraction.status, result=extraction.result,
        issues=extraction.issues or [], error=extraction.error,
    )  # fmt: skip


class SyncResult(BaseModel):
    status: str


@router.post("/documents/sync", response_model=SyncResult, status_code=status.HTTP_202_ACCEPTED)
async def sync_document(
    request: Request,
    event: Annotated[str, Form(pattern="^(upsert|delete)$")],
    odoo_attachment_id: Annotated[int, Form()],
    file: Annotated[UploadFile | None, File()] = None,
    name: Annotated[str | None, Form(max_length=255)] = None,
    checksum: Annotated[str | None, Form(max_length=64)] = None,
    write_date: Annotated[datetime | None, Form()] = None,
    res_model: Annotated[str | None, Form(max_length=100)] = None,
    res_id: Annotated[int | None, Form()] = None,
    call: OdooCall = Depends(verify_odoo_request),
    settings: Settings = Depends(get_app_settings),
    session: AsyncSession = Depends(get_session),
    storage: LocalFileStorage = Depends(get_storage),
    indexing: IndexingService = Depends(get_indexing_service),
):
    started = time.perf_counter()
    sync = OdooDocumentSync(session, storage)
    if event == "delete":
        result = "deleted" if await sync.delete(odoo_attachment_id) else "not_found"
        await _log(session, call, "POST documents/sync delete", started, 202)
        return SyncResult(status=result)
    if file is None or not name:
        raise BadRequestError("upsert needs a file and a name")
    data = await read_limited(file, settings.max_upload_bytes)
    document, result = await sync.upsert(
        attachment_id=odoo_attachment_id, name=name, data=data, checksum=checksum,
        write_date=write_date, res_model=res_model, res_id=res_id,
    )  # fmt: skip
    if result == "queued":
        indexing.schedule(document.id, call.request_id, None)
    await _log(session, call, "POST documents/sync upsert", started, 202)
    return SyncResult(status=result)
