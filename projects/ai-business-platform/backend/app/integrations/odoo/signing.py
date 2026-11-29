"""Request signing shared with the Odoo addon (docs/03-odoo-fastapi-contract.md section 1)."""

import hashlib
import hmac
import time

MAX_CLOCK_SKEW_SECONDS = 300


def compute_signature(secret: str, timestamp: str, request_id: str, method: str, path: str, body: bytes) -> str:
    """lowercase hex HMAC-SHA256(secret, "{timestamp}.{request_id}.{METHOD}.{path}.{sha256_hex(body)}")"""
    message = f"{timestamp}.{request_id}.{method.upper()}.{path}.{hashlib.sha256(body).hexdigest()}"
    return hmac.new(secret.encode(), message.encode(), hashlib.sha256).hexdigest()


def verify_signature(
    secret: str, *, timestamp: str, request_id: str, method: str, path: str, body: bytes,
    signature: str, now: float | None = None,
) -> bool:  # fmt: skip
    try:
        age = abs((now if now is not None else time.time()) - int(timestamp))
    except ValueError:
        return False
    if age > MAX_CLOCK_SKEW_SECONDS:
        return False
    expected = compute_signature(secret, timestamp, request_id, method, path, body)
    return hmac.compare_digest(expected, signature.lower())  # constant time


def signed_headers(secret: str, *, request_id: str, method: str, path: str, body: bytes, db: str | None = None) -> dict[str, str]:
    timestamp = str(int(time.time()))
    headers = {
        "X-Request-Id": request_id,
        "X-Timestamp": timestamp,
        "X-Signature": compute_signature(secret, timestamp, request_id, method, path, body),
    }
    if db:
        headers["X-Odoo-Db"] = db
    return headers
