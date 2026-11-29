import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query, Request, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.extraction.models import DocumentExtraction
from app.ai.extraction.schemas import InvoiceExtraction
from app.ai.extraction.service import ExtractionService
from app.api.dependencies import (
    enforce_ai_limits,
    get_document_service,
    get_extraction_service,
    get_session,
    require_permission,
)
from app.core.exceptions import NotFoundError
from app.core.permissions import PermissionCode
from app.modules.documents.service import DocumentService
from app.modules.users.models import User

router = APIRouter(prefix="/extractions", tags=["extractions"])


class ExtractionCreate(BaseModel):
    document_id: uuid.UUID


class ExtractionRead(BaseModel):
    id: uuid.UUID
    document_id: uuid.UUID | None
    status: str
    result: dict[str, Any] | None
    issues: list[dict[str, str]] | None
    confirmed_data: dict[str, Any] | None
    error: str | None
    model: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConfirmRequest(BaseModel):
    data: InvoiceExtraction  # the reviewed (possibly edited) values


async def _own_extraction(session: AsyncSession, user: User, extraction_id: uuid.UUID) -> DocumentExtraction:
    extraction = await ExtractionService.get(session, extraction_id)
    manager = PermissionCode.DOCUMENT_MANAGE.value in user.permission_codes
    if extraction.requested_by != user.id and not manager:
        raise NotFoundError("Extraction not found")  # same answer as "does not exist"
    return extraction


@router.post(
    "",
    response_model=ExtractionRead,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(enforce_ai_limits("extraction"))],
)
async def start_extraction(
    data: ExtractionCreate,
    request: Request,
    user: User = Depends(require_permission(PermissionCode.AI_EXTRACT)),
    documents: DocumentService = Depends(get_document_service),
    service: ExtractionService = Depends(get_extraction_service),
    session: AsyncSession = Depends(get_session),
):
    """Queue an AI extraction for a document the caller can read. Poll GET /extractions/{id}."""
    document = await documents.get(user, data.document_id)  # 404 unless visible to the caller
    extraction, _ = await service.create(session, document_id=document.id, requested_by=user.id)
    service.schedule(extraction.id, request.state.request_id, user.id)
    return extraction


@router.get("", response_model=list[ExtractionRead])
async def list_extractions(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(require_permission(PermissionCode.AI_EXTRACT)),
    session: AsyncSession = Depends(get_session),
):
    stmt = (
        select(DocumentExtraction)
        .where(DocumentExtraction.requested_by == user.id)
        .order_by(DocumentExtraction.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list((await session.execute(stmt)).scalars())


@router.get("/{extraction_id}", response_model=ExtractionRead)
async def get_extraction(
    extraction_id: uuid.UUID,
    user: User = Depends(require_permission(PermissionCode.AI_EXTRACT)),
    session: AsyncSession = Depends(get_session),
):
    return await _own_extraction(session, user, extraction_id)


@router.put("/{extraction_id}/confirm", response_model=ExtractionRead)
async def confirm_extraction(
    extraction_id: uuid.UUID,
    body: ConfirmRequest,
    user: User = Depends(require_permission(PermissionCode.AI_EXTRACT)),
    session: AsyncSession = Depends(get_session),
):
    """Human confirmation. Rejected with 422 while blocking validation errors remain."""
    extraction = await _own_extraction(session, user, extraction_id)
    await ExtractionService.confirm(session, extraction, body.data, user.id)
    return extraction


@router.post("/{extraction_id}/reject", response_model=ExtractionRead)
async def reject_extraction(
    extraction_id: uuid.UUID,
    user: User = Depends(require_permission(PermissionCode.AI_EXTRACT)),
    session: AsyncSession = Depends(get_session),
):
    extraction = await _own_extraction(session, user, extraction_id)
    await ExtractionService.reject(session, extraction)
    return extraction
