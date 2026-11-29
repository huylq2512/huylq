import uuid
from typing import Any

from fastapi import APIRouter, Depends, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.rag.service import IndexingService, KnowledgeService, passage_dicts
from app.api.dependencies import (
    enforce_ai_limits,
    get_document_service,
    get_indexing_service,
    get_knowledge_service,
    get_odoo_access_check,
    get_session,
    require_permission,
)
from app.core.exceptions import ForbiddenError
from app.core.permissions import PermissionCode
from app.modules.documents.service import DocumentService
from app.modules.users.models import User

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


class IndexStatus(BaseModel):
    document_id: uuid.UUID
    status: str


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=10)


class CitationRead(BaseModel):
    number: int
    document_id: uuid.UUID
    filename: str
    chunk_index: int
    snippet: str
    source: str


class AnswerRead(BaseModel):
    answer: str
    grounded: bool
    citations: list[CitationRead]


@router.post("/index/{document_id}", response_model=IndexStatus, status_code=status.HTTP_202_ACCEPTED)
async def index_document(
    document_id: uuid.UUID,
    request: Request,
    user: User = Depends(require_permission(PermissionCode.DOCUMENT_UPLOAD)),
    documents: DocumentService = Depends(get_document_service),
    indexing: IndexingService = Depends(get_indexing_service),
    session: AsyncSession = Depends(get_session),
):
    """(Re-)index a document for semantic search. Re-running replaces its chunks."""
    document = await documents.get(user, document_id)  # 404 unless visible
    if document.owner_id != user.id and PermissionCode.DOCUMENT_MANAGE.value not in user.permission_codes:
        raise ForbiddenError("Only the owner can index this document")
    document.processing_status = "processing"
    await session.commit()
    indexing.schedule(document.id, request.state.request_id, user.id)
    return IndexStatus(document_id=document.id, status="processing")


@router.post("/search", response_model=list[dict[str, Any]], dependencies=[Depends(enforce_ai_limits("rag"))])
async def search(
    data: SearchRequest,
    request: Request,
    user: User = Depends(require_permission(PermissionCode.AI_CHAT)),
    knowledge: KnowledgeService = Depends(get_knowledge_service),
    session: AsyncSession = Depends(get_session),
    odoo_check=Depends(get_odoo_access_check),
):
    chunks = await knowledge.search(
        session, user, data.query, top_k=data.top_k, request_id=request.state.request_id,
        can_manage_all=PermissionCode.DOCUMENT_MANAGE.value in user.permission_codes,
        odoo_access_check=odoo_check,
    )  # fmt: skip
    return passage_dicts(chunks)


@router.post("/ask", response_model=AnswerRead, dependencies=[Depends(enforce_ai_limits("rag"))])
async def ask(
    data: AskRequest,
    request: Request,
    user: User = Depends(require_permission(PermissionCode.AI_CHAT)),
    knowledge: KnowledgeService = Depends(get_knowledge_service),
    session: AsyncSession = Depends(get_session),
    odoo_check=Depends(get_odoo_access_check),
):
    """Answer from the documents the caller may read, with citations. No evidence = no model call."""
    result = await knowledge.answer(
        session, user, data.question, top_k=data.top_k, request_id=request.state.request_id,
        can_manage_all=PermissionCode.DOCUMENT_MANAGE.value in user.permission_codes,
        odoo_access_check=odoo_check,
    )  # fmt: skip
    return AnswerRead(
        answer=result.answer,
        grounded=result.grounded,
        citations=[CitationRead(**c.__dict__) for c in result.citations],
    )
