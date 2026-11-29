"""Signed webhook FastAPI -> Odoo when an extraction finishes (contract section 3).

Best effort by design: Odoo also polls, so a failed callback only costs latency.
"""

import json
import logging
import uuid
from urllib.parse import urlparse

import httpx

from app.ai.extraction.models import DocumentExtraction
from app.integrations.odoo.signing import signed_headers

logger = logging.getLogger(__name__)


def origin_of(url: str) -> str:
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}".lower()


def callback_allowed(url: str, allowed_origins: set[str]) -> bool:
    """SSRF guard: callbacks may only go to origins explicitly configured as Odoo's."""
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc) and origin_of(url) in allowed_origins


class ExtractionCallback:
    def __init__(self, http: httpx.AsyncClient, secret: str | None, allowed_origins: set[str]) -> None:
        self._http = http
        self._secret = secret
        self._allowed = allowed_origins

    async def __call__(self, extraction: DocumentExtraction) -> None:
        if extraction.origin != "odoo" or not extraction.callback_url or not self._secret:
            return
        if not callback_allowed(extraction.callback_url, self._allowed):
            logger.warning("callback_origin_not_allowed", extra={"extraction_id": str(extraction.id)})
            return
        body = json.dumps(
            {
                "extraction_id": str(extraction.id),
                "status": extraction.status,
                "request_id": extraction.idempotency_key,
            }
        ).encode()
        path = urlparse(extraction.callback_url).path
        headers = signed_headers(self._secret, request_id=uuid.uuid4().hex, method="POST", path=path, body=body)
        headers["Content-Type"] = "application/json"
        try:
            response = await self._http.post(extraction.callback_url, content=body, headers=headers, timeout=10)
            if response.status_code >= 400:
                logger.warning("callback_rejected", extra={"status": response.status_code})
        except httpx.HTTPError as exc:
            logger.warning("callback_failed", extra={"error": type(exc).__name__})
