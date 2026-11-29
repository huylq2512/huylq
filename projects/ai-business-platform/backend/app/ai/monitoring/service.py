"""Recording of AI executions and token usage, plus cost estimation and usage limits.

Records are written in their OWN short transactions so they survive request failures: a failed
or rolled-back AI call is exactly the one you want a log of. Nothing here stores prompts,
document text or model outputs, only metadata.
"""

import logging
import time
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import AsyncIterator

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ai.monitoring.models import AIExecution, AIUsageLog
from app.ai.providers.base import Usage

logger = logging.getLogger(__name__)


def estimate_cost(prices: dict[str, dict[str, float]], usage: Usage) -> Decimal | None:
    """USD estimate from configured per-million-token prices; None when the model is unpriced."""
    price = prices.get(usage.model)
    if not price:
        return None
    cost = (
        Decimal(str(price.get("input_per_1m", 0))) * usage.input_tokens
        + Decimal(str(price.get("output_per_1m", 0))) * usage.output_tokens
    ) / Decimal(1_000_000)
    return cost.quantize(Decimal("0.000001"))


class ExecutionRun:
    """Handle yielded by `AIMonitor.execution`; collects usage while the operation runs."""

    def __init__(self, execution_id: uuid.UUID, monitor: "AIMonitor", user_id: uuid.UUID | None) -> None:
        self.id = execution_id
        self._monitor = monitor
        self._user_id = user_id
        self.usages: list[Usage] = []
        self.model: str | None = None
        self.status = "success"  # an operation may set "pending_approval"

    async def add_usage(self, usage: Usage) -> None:
        self.usages.append(usage)
        self.model = usage.model or self.model
        await self._monitor.record_usage(self.id, self._user_id, usage)


class AIMonitor:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        provider_name: str,
        prices: dict[str, dict[str, float]],
    ) -> None:
        self._factory = session_factory
        self._provider = provider_name
        self._prices = prices

    @asynccontextmanager
    async def execution(
        self,
        feature: str,
        user_id: uuid.UUID | None,
        request_id: str,
        conversation_id: uuid.UUID | None = None,
    ) -> AsyncIterator[ExecutionRun]:
        execution_id = uuid.uuid4()
        async with self._factory() as session:
            session.add(
                AIExecution(
                    id=execution_id,
                    request_id=request_id,
                    user_id=user_id,
                    conversation_id=conversation_id,
                    feature=feature,
                    provider=self._provider,
                    status="running",
                )
            )
            await session.commit()
        run = ExecutionRun(execution_id, self, user_id)
        started = time.perf_counter()
        error: BaseException | None = None
        try:
            yield run
        except BaseException as exc:
            error = exc
            raise
        finally:
            await self._finish(run, started, error)

    async def record_usage(self, execution_id: uuid.UUID, user_id: uuid.UUID | None, usage: Usage) -> None:
        async with self._factory() as session:
            session.add(
                AIUsageLog(
                    execution_id=execution_id,
                    user_id=user_id,
                    model=usage.model,
                    input_tokens=usage.input_tokens,
                    output_tokens=usage.output_tokens,
                    estimated_cost=estimate_cost(self._prices, usage),
                )
            )
            await session.commit()

    async def _finish(self, run: ExecutionRun, started: float, error: BaseException | None) -> None:
        try:
            async with self._factory() as session:
                execution = await session.get(AIExecution, run.id)
                if execution is None:
                    return
                costs = [estimate_cost(self._prices, u) for u in run.usages]
                execution.status = "error" if error else run.status
                execution.model = run.model
                execution.input_tokens = sum(u.input_tokens for u in run.usages)
                execution.output_tokens = sum(u.output_tokens for u in run.usages)
                execution.estimated_cost = (
                    sum((c for c in costs if c is not None), Decimal(0))
                    if costs and all(c is not None for c in costs)
                    else None
                )
                execution.duration_ms = int((time.perf_counter() - started) * 1000)
                if error:
                    execution.error_code = getattr(error, "code", type(error).__name__)
                    execution.error_message = str(error)[:500]
                await session.commit()
        except Exception:  # never mask the real outcome with a logging failure
            logger.exception("ai_execution_log_failed")

    async def tokens_used_since(self, user_id: uuid.UUID, since: datetime) -> int:
        async with self._factory() as session:
            total = await session.scalar(
                select(func.coalesce(func.sum(AIUsageLog.input_tokens + AIUsageLog.output_tokens), 0)).where(
                    AIUsageLog.user_id == user_id, AIUsageLog.created_at >= since
                )
            )
            return int(total or 0)

    async def tokens_used_today(self, user_id: uuid.UUID) -> int:
        return await self.tokens_used_since(user_id, datetime.now(UTC) - timedelta(days=1))
