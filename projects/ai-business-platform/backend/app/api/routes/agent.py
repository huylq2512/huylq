import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agents.runtime import AgentReply, AgentService
from app.ai.monitoring.models import ApprovalRequest, Conversation, ConversationMessage
from app.api.dependencies import (
    get_agent_service,
    get_optional_gateway,
    get_session,
    make_odoo_access_check,
    require_permission,
)
from app.core.exceptions import NotFoundError
from app.core.permissions import PermissionCode
from app.integrations.gateway import BusinessGateway
from app.modules.users.models import User

router = APIRouter(prefix="/agent", tags=["agent"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: uuid.UUID | None = None


class ApprovalRead(BaseModel):
    id: uuid.UUID
    tool: str
    summary: str
    arguments: dict[str, Any]
    action_hash: str  # send this back when approving: binds the decision to this exact action
    expires_at: datetime
    status: str


class ChatResponse(BaseModel):
    conversation_id: uuid.UUID | None
    status: str  # completed | pending_approval | incomplete
    reply: str
    approval: ApprovalRead | None = None
    tools_used: list[dict[str, str]]


class DecisionRequest(BaseModel):
    approve: bool
    action_hash: str = Field(min_length=64, max_length=64)


def _response(reply: AgentReply) -> ChatResponse:
    approval = reply.approval
    return ChatResponse(
        conversation_id=reply.conversation_id,
        status=reply.status,
        reply=reply.reply,
        approval=ApprovalRead(**approval.__dict__) if approval else None,
        tools_used=reply.tools_used,
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(
    data: ChatRequest,
    request: Request,
    user: User = Depends(require_permission(PermissionCode.AI_CHAT)),
    agent: AgentService = Depends(get_agent_service),
    gateway: BusinessGateway | None = Depends(get_optional_gateway),
):
    """Natural-language assistant. Read-only questions are answered directly; changes are
    proposed and wait for POST /agent/approvals/{id}/decision."""
    reply = await agent.chat(
        user, data.message, data.conversation_id, request.state.request_id,
        gateway, make_odoo_access_check(gateway),
    )  # fmt: skip
    return _response(reply)


@router.post("/approvals/{approval_id}/decision", response_model=ChatResponse)
async def decide(
    approval_id: uuid.UUID,
    data: DecisionRequest,
    request: Request,
    user: User = Depends(require_permission(PermissionCode.AI_APPROVE)),
    agent: AgentService = Depends(get_agent_service),
    gateway: BusinessGateway | None = Depends(get_optional_gateway),
):
    reply = await agent.decide(
        user, approval_id, data.approve, data.action_hash, request.state.request_id,
        gateway, make_odoo_access_check(gateway),
    )  # fmt: skip
    return _response(reply)


@router.get("/approvals", response_model=list[ApprovalRead])
async def list_approvals(
    status: str = Query("pending", pattern="^(pending|approved|rejected|expired|executed|failed)$"),
    user: User = Depends(require_permission(PermissionCode.AI_CHAT)),
    session: AsyncSession = Depends(get_session),
):
    stmt = (
        select(ApprovalRequest)
        .where(ApprovalRequest.user_id == user.id, ApprovalRequest.status == status)
        .order_by(ApprovalRequest.created_at.desc())
        .limit(50)
    )
    return [
        ApprovalRead(
            id=a.id, tool=a.tool_name, summary=a.summary, arguments=a.arguments,
            action_hash=a.action_hash, expires_at=a.expires_at, status=a.status,
        )
        for a in (await session.execute(stmt)).scalars()
    ]  # fmt: skip


@router.get("/conversations")
async def list_conversations(
    user: User = Depends(require_permission(PermissionCode.AI_CHAT)),
    session: AsyncSession = Depends(get_session),
):
    stmt = select(Conversation).where(Conversation.user_id == user.id).order_by(Conversation.updated_at.desc()).limit(50)
    return [
        {"id": str(c.id), "title": c.title, "updated_at": c.updated_at.isoformat()}
        for c in (await session.execute(stmt)).scalars()
    ]


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: uuid.UUID,
    user: User = Depends(require_permission(PermissionCode.AI_CHAT)),
    session: AsyncSession = Depends(get_session),
):
    conversation = await session.get(Conversation, conversation_id)
    if conversation is None or conversation.user_id != user.id:
        raise NotFoundError("Conversation not found")
    rows = (
        await session.execute(
            select(ConversationMessage.seq, ConversationMessage.item)
            .where(ConversationMessage.conversation_id == conversation_id)
            .order_by(ConversationMessage.seq)
        )
    ).all()
    return {"id": str(conversation.id), "title": conversation.title, "items": [{"seq": s, **i} for s, i in rows]}
