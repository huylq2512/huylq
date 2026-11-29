"""Reusable async client for Odoo 18's JSON-RPC endpoint (`/jsonrpc`, service `object`).

- Authenticates as the real Odoo user (login + password or API key), so Odoo ACLs and record
  rules apply. There is no sudo and no shared super-account.
- Never touches Odoo's PostgreSQL.
- Timeouts everywhere; retries with exponential backoff ONLY for calls the caller marks as
  safe to repeat (reads); connection problems and timeouts become typed errors.
- Every call is reported to an optional recorder (integration log) with a correlation id.
- Secrets are never logged or included in error details.
"""

import asyncio
import itertools
import logging
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

import httpx

from app.integrations.odoo.errors import (
    OdooAccessError,
    OdooAuthError,
    OdooNotFoundError,
    OdooTimeoutError,
    OdooUnavailableError,
    OdooUpstreamError,
    OdooValidationError,
)

logger = logging.getLogger(__name__)

_RETRYABLE_HTTP = {502, 503, 504}
_request_ids = itertools.count(1)


@dataclass(frozen=True)
class OdooCredentials:
    login: str
    secret: str  # password or API key; never logged
    uid: int

    def __repr__(self) -> str:  # keep the secret out of tracebacks and logs
        return f"OdooCredentials(login={self.login!r}, uid={self.uid})"


@dataclass(frozen=True)
class CallRecord:
    operation: str
    status: str  # "success" | "error"
    duration_ms: int
    attempts: int
    correlation_id: str
    odoo_login: str | None
    http_status: int | None = None
    error_code: str | None = None
    error_message: str | None = None


Recorder = Callable[[CallRecord], Awaitable[None]]


def map_rpc_error(error: dict[str, Any]) -> Exception:
    """Translate a JSON-RPC `error` object into one of our typed errors."""
    data = error.get("data") or {}
    name: str = data.get("name") or ""
    message: str = data.get("message") or error.get("message") or "Odoo error"
    short = name.rsplit(".", 1)[-1]
    if short == "AccessDenied":
        return OdooAuthError("Odoo rejected the stored credentials")
    if short in {"AccessError", "SessionExpiredException"}:
        return OdooAccessError(message)
    if short == "MissingError":
        return OdooNotFoundError(message)
    if short in {"UserError", "ValidationError", "RedirectWarning", "ConcurrencyError"}:
        # These messages are written for end users by Odoo and are safe to relay.
        return OdooValidationError(message, details={"odoo_exception": short})
    # Anything else (KeyError, AttributeError, ...) is a bug or misuse: never leak the trace.
    logger.error("odoo_unexpected_error", extra={"odoo_exception": name or "unknown"})
    return OdooUpstreamError("Odoo reported an internal error", details={"odoo_exception": short})


class OdooClient:
    def __init__(
        self,
        *,
        base_url: str,
        db: str,
        http: httpx.AsyncClient,
        timeout: float = 15.0,
        max_retries: int = 2,
        backoff_base: float = 0.5,
        recorder: Recorder | None = None,
    ) -> None:
        self._url = base_url.rstrip("/") + "/jsonrpc"
        self._db = db
        self._http = http
        self._timeout = timeout
        self._max_retries = max_retries
        self._backoff = backoff_base
        self._recorder = recorder

    def with_recorder(self, recorder: Recorder | None) -> "OdooClient":
        """A copy bound to a per-request recorder (the HTTP connection pool is shared)."""
        return OdooClient(
            base_url=self._url.removesuffix("/jsonrpc"),
            db=self._db,
            http=self._http,
            timeout=self._timeout,
            max_retries=self._max_retries,
            backoff_base=self._backoff,
            recorder=recorder,
        )

    async def authenticate(
        self, login: str, secret: str, *, correlation_id: str | None = None
    ) -> int:
        """Return the Odoo uid for these credentials or raise OdooAuthError."""

        def must_be_uid(result: Any) -> None:
            # Odoo answers `false` (not an error) for wrong credentials. Checked inside _rpc so
            # that the failure is recorded as an error in the integration log.
            if not isinstance(result, int) or isinstance(result, bool) or result <= 0:
                raise OdooAuthError("Odoo rejected the credentials")

        return await self._rpc(
            "common",
            "authenticate",
            [self._db, login, secret, {}],
            operation="common.authenticate",
            odoo_login=login,
            retry=True,  # read-like and idempotent
            correlation_id=correlation_id,
            check=must_be_uid,
        )

    async def call(
        self,
        creds: OdooCredentials,
        model: str,
        method: str,
        args: list[Any] | None = None,
        kwargs: dict[str, Any] | None = None,
        *,
        retry: bool = False,
        correlation_id: str | None = None,
    ) -> Any:
        """execute_kw as the credentials' user.

        `retry=True` only for operations that are safe to repeat (reads, or writes protected by
        an idempotency key). A timed-out write may or may not have happened in Odoo, so blind
        retries of writes could create duplicates.
        """
        return await self._rpc(
            "object",
            "execute_kw",
            [self._db, creds.uid, creds.secret, model, method, args or [], kwargs or {}],
            operation=f"{model}.{method}",
            odoo_login=creds.login,
            retry=retry,
            correlation_id=correlation_id,
        )

    async def _rpc(
        self,
        service: str,
        method: str,
        args: list[Any],
        *,
        operation: str,
        odoo_login: str | None,
        retry: bool,
        correlation_id: str | None,
        check: Callable[[Any], None] | None = None,
    ) -> Any:
        correlation_id = correlation_id or uuid.uuid4().hex
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {"service": service, "method": method, "args": args},
            "id": next(_request_ids),
        }
        attempts_allowed = 1 + (self._max_retries if retry else 0)
        started = time.perf_counter()
        attempt = 0
        http_status: int | None = None
        while True:
            attempt += 1
            try:
                response = await self._http.post(
                    self._url,
                    json=payload,
                    timeout=self._timeout,
                    headers={"X-Request-Id": correlation_id},
                )
                http_status = response.status_code
                if http_status in _RETRYABLE_HTTP:
                    raise _Retryable(f"HTTP {http_status}")
                if http_status >= 400:
                    raise OdooUpstreamError(f"Odoo answered HTTP {http_status}")
                try:
                    body = response.json()
                except ValueError:
                    raise OdooUpstreamError("Odoo returned a response that is not JSON") from None
                if not isinstance(body, dict):
                    raise OdooUpstreamError("Odoo returned an unexpected response")
                if "error" in body:
                    raise map_rpc_error(body["error"])
                if "result" not in body:
                    raise OdooUpstreamError("Odoo response has neither result nor error")
                if check is not None:
                    check(body["result"])
                await self._record(
                    "success", operation, started, attempt, correlation_id, odoo_login, http_status
                )
                return body["result"]
            except (httpx.TimeoutException, httpx.NetworkError, _Retryable) as exc:
                if attempt < attempts_allowed:
                    await asyncio.sleep(self._backoff * 2 ** (attempt - 1))
                    continue
                error = self._to_typed(exc)
            except Exception as exc:  # typed errors raised above, or unexpected ones
                error = exc
            await self._record(
                "error", operation, started, attempt, correlation_id, odoo_login, http_status, error
            )
            raise error

    @staticmethod
    def _to_typed(exc: Exception) -> Exception:
        if isinstance(exc, httpx.TimeoutException):
            return OdooTimeoutError("Odoo did not answer in time")
        if isinstance(exc, _Retryable):
            return OdooUnavailableError("Odoo is temporarily unavailable")
        return OdooUnavailableError("Cannot reach Odoo")

    async def _record(
        self,
        status: str,
        operation: str,
        started: float,
        attempts: int,
        correlation_id: str,
        odoo_login: str | None,
        http_status: int | None,
        error: Exception | None = None,
    ) -> None:
        if self._recorder is None:
            return
        record = CallRecord(
            operation=operation,
            status=status,
            duration_ms=int((time.perf_counter() - started) * 1000),
            attempts=attempts,
            correlation_id=correlation_id,
            odoo_login=odoo_login,
            http_status=http_status,
            error_code=getattr(error, "code", type(error).__name__) if error else None,
            error_message=str(error)[:500] if error else None,
        )
        try:
            await self._recorder(record)
        except Exception:  # logging must never break the business call
            logger.exception("integration_log_failed")


class _Retryable(Exception):
    """Internal marker for HTTP statuses worth retrying."""
