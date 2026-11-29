import httpx
import pytest

from app.integrations.odoo.client import CallRecord, OdooClient, OdooCredentials
from app.integrations.odoo.errors import (
    OdooAccessError,
    OdooAuthError,
    OdooNotFoundError,
    OdooTimeoutError,
    OdooUnavailableError,
    OdooUpstreamError,
    OdooValidationError,
)

CREDS = OdooCredentials(login="alice", secret="super-secret-key", uid=7)


def rpc_error(name: str, message: str = "boom") -> dict:
    return {"jsonrpc": "2.0", "id": 1, "error": {"code": 200, "message": "Odoo Server Error",
                                                   "data": {"name": name, "message": message, "debug": "Traceback SECRET-PATH"}}}  # fmt: skip


def make_client(handler, *, max_retries=2, recorder=None) -> tuple[OdooClient, list[httpx.Request]]:
    seen: list[httpx.Request] = []

    def wrapped(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return handler(request, len(seen))

    http = httpx.AsyncClient(transport=httpx.MockTransport(wrapped))
    client = OdooClient(
        base_url="http://odoo.test", db="testdb", http=http, max_retries=max_retries,
        backoff_base=0, recorder=recorder,
    )  # fmt: skip
    return client, seen


def ok(result):
    return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": result})


async def test_call_sends_execute_kw_as_the_user():
    client, seen = make_client(lambda req, n: ok([{"id": 1}]))

    result = await client.call(CREDS, "res.partner", "search_read", [[]], {"limit": 1})

    assert result == [{"id": 1}]
    body = seen[0].read()
    import json

    params = json.loads(body)["params"]
    assert params["service"] == "object" and params["method"] == "execute_kw"
    assert params["args"] == ["testdb", 7, "super-secret-key", "res.partner", "search_read", [[]], {"limit": 1}]
    assert str(seen[0].url) == "http://odoo.test/jsonrpc"


async def test_authenticate_returns_uid_or_raises():
    client, _ = make_client(lambda req, n: ok(42))
    assert await client.authenticate("a", "b") == 42

    bad, _ = make_client(lambda req, n: ok(False))
    with pytest.raises(OdooAuthError):
        await bad.authenticate("a", "wrong")


@pytest.mark.parametrize(
    ("odoo_name", "expected"),
    [
        ("odoo.exceptions.AccessDenied", OdooAuthError),
        ("odoo.exceptions.AccessError", OdooAccessError),
        ("odoo.exceptions.MissingError", OdooNotFoundError),
        ("odoo.exceptions.UserError", OdooValidationError),
        ("odoo.exceptions.ValidationError", OdooValidationError),
        ("builtins.KeyError", OdooUpstreamError),
    ],
)
async def test_odoo_errors_are_mapped(odoo_name, expected):
    client, _ = make_client(lambda req, n: httpx.Response(200, json=rpc_error(odoo_name, "nope")))

    with pytest.raises(expected):
        await client.call(CREDS, "sale.order", "create", [{}])


async def test_internal_odoo_errors_do_not_leak_traces():
    client, _ = make_client(lambda req, n: httpx.Response(200, json=rpc_error("builtins.KeyError", "x")))

    with pytest.raises(OdooUpstreamError) as info:
        await client.call(CREDS, "x.y", "z")

    assert "SECRET-PATH" not in str(info.value) and "SECRET-PATH" not in str(info.value.details)


async def test_user_errors_relay_odoo_message():
    client, _ = make_client(lambda req, n: httpx.Response(200, json=rpc_error("odoo.exceptions.UserError", "Product is archived")))

    with pytest.raises(OdooValidationError) as info:
        await client.call(CREDS, "sale.order", "create", [{}])

    assert info.value.message == "Product is archived"
    assert info.value.status_code == 422


async def test_retry_on_timeout_then_success():
    def handler(req, n):
        if n < 3:
            raise httpx.ReadTimeout("slow")
        return ok("fine")

    client, seen = make_client(handler, max_retries=2)

    assert await client.call(CREDS, "m", "read", retry=True) == "fine"
    assert len(seen) == 3


async def test_timeout_without_retry_makes_a_single_attempt():
    client, seen = make_client(lambda req, n: (_ for _ in ()).throw(httpx.ReadTimeout("slow")))

    with pytest.raises(OdooTimeoutError):
        await client.call(CREDS, "sale.order", "create", [{}], retry=False)

    assert len(seen) == 1  # a timed-out write is never blindly repeated


async def test_retries_are_exhausted_then_typed_error():
    client, seen = make_client(lambda req, n: (_ for _ in ()).throw(httpx.ReadTimeout("slow")), max_retries=2)

    with pytest.raises(OdooTimeoutError):
        await client.call(CREDS, "m", "read", retry=True)

    assert len(seen) == 3


async def test_connection_error_is_unavailable():
    client, _ = make_client(lambda req, n: (_ for _ in ()).throw(httpx.ConnectError("refused")), max_retries=0)

    with pytest.raises(OdooUnavailableError):
        await client.call(CREDS, "m", "read", retry=True)


async def test_http_503_is_retried_and_500_is_not():
    flaky, seen = make_client(lambda req, n: httpx.Response(503) if n == 1 else ok(1))
    assert await flaky.call(CREDS, "m", "read", retry=True) == 1 and len(seen) == 2

    broken, seen2 = make_client(lambda req, n: httpx.Response(500))
    with pytest.raises(OdooUpstreamError):
        await broken.call(CREDS, "m", "read", retry=True)
    assert len(seen2) == 1


@pytest.mark.parametrize("response", [httpx.Response(200, text="<html>"), httpx.Response(200, json=[1]), httpx.Response(200, json={"id": 1})])
async def test_malformed_responses_are_rejected(response):
    client, _ = make_client(lambda req, n: response)

    with pytest.raises(OdooUpstreamError):
        await client.call(CREDS, "m", "read")


async def test_every_call_is_recorded_without_secrets():
    records: list[CallRecord] = []

    async def recorder(record: CallRecord) -> None:
        records.append(record)

    client, _ = make_client(
        lambda req, n: httpx.Response(200, json=rpc_error("odoo.exceptions.AccessError", "denied")),
        recorder=recorder,
    )
    with pytest.raises(OdooAccessError):
        await client.call(CREDS, "sale.order", "create", [{}], correlation_id="corr-1")

    ok_client, _ = make_client(lambda req, n: ok(1), recorder=recorder)
    await ok_client.call(CREDS, "m", "read", correlation_id="corr-2")

    assert [r.status for r in records] == ["error", "success"]
    assert records[0].operation == "sale.order.create" and records[0].correlation_id == "corr-1"
    assert records[0].error_code == "odoo_access_denied" and records[0].odoo_login == "alice"
    assert "super-secret-key" not in repr(records)
    assert "super-secret-key" not in repr(CREDS)


async def test_a_failing_recorder_never_breaks_the_call():
    async def broken_recorder(record: CallRecord) -> None:
        raise RuntimeError("log database down")

    client, _ = make_client(lambda req, n: ok("fine"), recorder=broken_recorder)

    assert await client.call(CREDS, "m", "read") == "fine"
