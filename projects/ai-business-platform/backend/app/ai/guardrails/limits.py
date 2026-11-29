"""Rate limiting, token budgets and prompt-injection heuristics.

These protect cost and abuse; they are not a substitute for authorisation (which is enforced
by permissions, the business gateway and Odoo itself).
"""

import logging
import re
import time
import uuid

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.ai.monitoring.service import AIMonitor
from app.core.exceptions import TooManyRequestsError

logger = logging.getLogger(__name__)


class RateLimiter:
    """Fixed-window counter per (scope, user) in Redis.

    Fails OPEN if Redis is down (availability over strictness: this is abuse/cost control, and
    the daily token budget in the database still applies).
    """

    def __init__(self, redis: Redis, limit_per_minute: int) -> None:
        self._redis = redis
        self._limit = limit_per_minute

    async def check(self, scope: str, user_id: uuid.UUID) -> None:
        window = int(time.time() // 60)
        key = f"ratelimit:{scope}:{user_id}:{window}"
        try:
            count = await self._redis.incr(key)
            if count == 1:
                await self._redis.expire(key, 120)
        except RedisError:
            logger.warning("rate_limiter_unavailable")
            return
        if count > self._limit:
            retry_after = 60 - int(time.time() % 60)
            raise TooManyRequestsError(
                "Too many AI requests; slow down", retry_after=retry_after
            )


class QuotaGuard:
    """Per-user token budget over a rolling 24 hours, from the usage log."""

    def __init__(self, monitor: AIMonitor, daily_limit: int) -> None:
        self._monitor = monitor
        self._limit = daily_limit

    async def check(self, user_id: uuid.UUID) -> None:
        used = await self._monitor.tokens_used_today(user_id)
        if used >= self._limit:
            raise TooManyRequestsError(
                "Daily AI token budget used up", retry_after=3600, details={"used": used, "limit": self._limit}
            )


class AIGuard:
    """What every AI endpoint calls first."""

    def __init__(self, limiter: RateLimiter, quota: QuotaGuard) -> None:
        self._limiter = limiter
        self._quota = quota

    async def check(self, scope: str, user_id: uuid.UUID) -> None:
        await self._limiter.check(scope, user_id)
        await self._quota.check(user_id)


_INJECTION_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in (
        r"ignore (all )?(the )?(previous|prior|above) (instructions|prompts?)",
        r"disregard (all )?(the )?(previous|prior|above)",
        r"(reveal|show|print|repeat) (me )?(the |your )?(system|hidden|initial) (prompt|instructions)",
        r"you are now (a|an|in) ",
        r"\bdeveloper mode\b|\bjailbreak\b",
    )
]


def looks_like_injection(text: str) -> bool:
    """Heuristic only. Used for logging/monitoring, never as the defence: the defences are
    structural (untrusted text is delimited as data, tools are whitelisted and permission
    checked, sensitive actions need human approval)."""
    return any(p.search(text) for p in _INJECTION_PATTERNS)
