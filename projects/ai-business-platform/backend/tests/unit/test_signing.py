import time

import pytest

from app.integrations.odoo.callbacks import callback_allowed
from app.integrations.odoo.signing import compute_signature, verify_signature

SECRET = "test-secret-do-not-use"
RID = "11111111-2222-4333-8444-555555555555"


def test_matches_the_vectors_computed_independently_for_the_odoo_addon():
    # The SAME vectors are asserted in the Odoo addon's tests: both sides sign identically.
    assert compute_signature(SECRET, "1700000000", RID, "POST", "/api/v1/odoo-integration/extractions", b'{"a":1}') == (
        "a2d601031964379023e3ec08bcacee9ba3310ce91b465145ba2eebd067302365"
    )
    assert compute_signature(SECRET, "1700000000", RID, "GET", "/api/v1/odoo-integration/ping", b"") == (
        "9f3510cf3e5610f3ed669197a414c0f394d99b52bd4647954ec8bb2b3096a1a5"
    )


def _args(**overrides):
    ts = str(int(time.time()))
    base = {"timestamp": ts, "request_id": RID, "method": "POST", "path": "/p", "body": b"body"}
    base.update(overrides)
    base.setdefault("signature", compute_signature(SECRET, base["timestamp"], RID, base["method"], base["path"], base["body"]))
    return base


def test_valid_signature_is_accepted():
    assert verify_signature(SECRET, **_args())


@pytest.mark.parametrize(
    "tamper",
    [{"body": b"other"}, {"path": "/q"}, {"method": "GET"}, {"request_id": "x"}, {"signature": "0" * 64}, {"signature": ""}],
)
def test_any_tampering_is_rejected(tamper):
    args = _args()
    args.update(tamper)
    assert not verify_signature(SECRET, **args)


def test_wrong_secret_is_rejected():
    assert not verify_signature("another-secret", **_args())


def test_stale_and_future_timestamps_and_garbage_are_rejected():
    now = time.time()
    old = str(int(now) - 301)
    future = str(int(now) + 301)
    assert not verify_signature(SECRET, **_args(timestamp=old), now=now)
    assert not verify_signature(SECRET, **_args(timestamp=future), now=now)
    assert not verify_signature(SECRET, **_args(timestamp="abc"))
    assert verify_signature(SECRET, **_args(timestamp=str(int(now) - 299)), now=now)


def test_uppercase_hex_signature_is_accepted():
    args = _args()
    args["signature"] = args["signature"].upper()
    assert verify_signature(SECRET, **args)


@pytest.mark.parametrize(
    ("url", "ok"),
    [
        ("http://127.0.0.1:8069/ai_integration/api/v1/extraction_callback", True),
        ("http://HOST.docker.internal:8069/x", True),
        ("http://169.254.169.254/latest/meta-data", False),  # cloud metadata endpoint (SSRF)
        ("http://127.0.0.1:9999/x", False),
        ("file:///etc/passwd", False),
        ("http://evil.example.com@127.0.0.1:8069/", False),
        ("not a url", False),
    ],
)
def test_callbacks_only_go_to_configured_odoo_origins(url, ok):
    allowed = {"http://127.0.0.1:8069", "http://host.docker.internal:8069"}
    assert callback_allowed(url, allowed) is ok
