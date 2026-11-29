import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.monitoring.models import AIExecution, AIToolExecution, AIUsageLog
from app.api.dependencies import get_session, require_permission
from app.core.exceptions import ForbiddenError
from app.core.permissions import PermissionCode
from app.modules.users.models import User

router = APIRouter(prefix="/ai", tags=["ai-monitoring"])


class UsageRow(BaseModel):
    key: str
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal | None  # None when no price is configured for the model
    calls: int


class UsageSummary(BaseModel):
    period_days: int
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal | None
    by_model: list[UsageRow]
    by_user: list[UsageRow] | None = None  # only with everyone=true


class ExecutionRead(BaseModel):
    id: uuid.UUID
    request_id: str
    feature: str
    provider: str
    model: str | None
    status: str
    error_code: str | None
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal | None
    duration_ms: int | None
    tool_calls: int
    created_at: datetime


def _rows(result, label) -> list[UsageRow]:
    return [
        UsageRow(
            key=str(label(r)), input_tokens=int(r.i or 0), output_tokens=int(r.o or 0),
            estimated_cost=r.c, calls=int(r.n),
        )
        for r in result
    ]  # fmt: skip


@router.get("/usage", response_model=UsageSummary)
async def usage(
    days: int = Query(30, ge=1, le=365),
    everyone: bool = Query(False, description="All users; needs ai:usage_read"),
    user: User = Depends(require_permission(PermissionCode.AI_CHAT)),
    session: AsyncSession = Depends(get_session),
):
    if everyone and PermissionCode.AI_USAGE_READ.value not in user.permission_codes:
        raise ForbiddenError("You do not have permission to see other users' usage")
    since = datetime.now(UTC) - timedelta(days=days)
    scope = [AIUsageLog.created_at >= since] + ([] if everyone else [AIUsageLog.user_id == user.id])
    columns = (
        func.sum(AIUsageLog.input_tokens).label("i"), func.sum(AIUsageLog.output_tokens).label("o"),
        # cost is only a total when EVERY row is priced; one unpriced call makes it unknown
        func.sum(AIUsageLog.estimated_cost).label("c"), func.count().label("n"),
    )  # fmt: skip
    by_model = (await session.execute(select(AIUsageLog.model, *columns).where(*scope).group_by(AIUsageLog.model))).all()
    totals = (await session.execute(select(*columns, func.count(AIUsageLog.estimated_cost).label("priced")).where(*scope))).one()
    by_user = None
    if everyone:
        by_user = _rows((await session.execute(select(AIUsageLog.user_id, *columns).where(*scope).group_by(AIUsageLog.user_id))).all(), lambda r: r[0])
    return UsageSummary(
        period_days=days, input_tokens=int(totals.i or 0), output_tokens=int(totals.o or 0),
        estimated_cost=totals.c if totals.n and totals.priced == totals.n else None,
        by_model=_rows(by_model, lambda r: r[0]), by_user=by_user,
    )  # fmt: skip


@router.get("/executions", response_model=list[ExecutionRead])
async def executions(
    limit: int = Query(50, ge=1, le=200),
    everyone: bool = Query(False),
    user: User = Depends(require_permission(PermissionCode.AI_CHAT)),
    session: AsyncSession = Depends(get_session),
):
    if everyone and PermissionCode.AI_USAGE_READ.value not in user.permission_codes:
        raise ForbiddenError("You do not have permission to see other users' executions")
    tool_count = (
        select(func.count()).where(AIToolExecution.execution_id == AIExecution.id).scalar_subquery()
    )
    stmt = select(AIExecution, tool_count.label("tools")).order_by(AIExecution.created_at.desc()).limit(limit)
    if not everyone:
        stmt = stmt.where(AIExecution.user_id == user.id)
    return [
        ExecutionRead(
            id=e.id, request_id=e.request_id, feature=e.feature, provider=e.provider, model=e.model,
            status=e.status, error_code=e.error_code, input_tokens=e.input_tokens, output_tokens=e.output_tokens,
            estimated_cost=e.estimated_cost, duration_ms=e.duration_ms, tool_calls=int(n), created_at=e.created_at,
        )
        for e, n in (await session.execute(stmt)).all()
    ]  # fmt: skip
