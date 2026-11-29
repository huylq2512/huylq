"""ASGI middleware that keeps the exact request bytes for selected paths.

Signed requests (Odoo -> FastAPI) are authenticated over the raw body. FastAPI parses multipart
bodies BEFORE dependencies run and does not keep the bytes, so the body is captured here,
then replayed to the application untouched.
"""

import json
from typing import Any

from starlette.types import ASGIApp, Message, Receive, Scope, Send


class RawBodyMiddleware:
    def __init__(self, app: ASGIApp, path_prefix: str, max_bytes: int) -> None:
        self.app = app
        self._prefix = path_prefix
        self._max = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope["path"].startswith(self._prefix):
            await self.app(scope, receive, send)
            return

        chunks: list[bytes] = []
        size = 0
        while True:
            message = await receive()
            if message["type"] != "http.request":  # client went away
                return
            body = message.get("body", b"")
            size += len(body)
            if size > self._max:
                await self._too_large(send)
                return
            chunks.append(body)
            if not message.get("more_body", False):
                break
        raw = b"".join(chunks)
        scope.setdefault("state", {})["raw_body"] = raw

        delivered = False

        async def replay() -> Message:
            nonlocal delivered
            if not delivered:
                delivered = True
                return {"type": "http.request", "body": raw, "more_body": False}
            return await receive()  # later calls: disconnect notifications

        await self.app(scope, replay, send)

    @staticmethod
    async def _too_large(send: Send) -> None:
        payload: dict[str, Any] = {"error": {"code": "payload_too_large", "message": "Request body too large", "request_id": None, "details": None}}
        body = json.dumps(payload).encode()
        await send({"type": "http.response.start", "status": 413, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
