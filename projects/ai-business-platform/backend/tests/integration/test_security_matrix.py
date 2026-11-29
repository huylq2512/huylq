"""Security checks that look at the WHOLE API surface instead of one endpoint at a time."""

import re
import uuid

import pytest
from sqlalchemy import select

from app.ai.monitoring.models import AIExecution, AIUsageLog
from app.core.security import hash_password
from app.modules.auth.models import Role
from app.modules.users.models import User

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

PASSWORD = "S3cure-password!"
# Endpoints that are intentionally reachable without a user token.
PUBLIC = {
    ("GET", "/health"),
    ("GET", "/health/ready"),
    ("POST", "/api/v1/auth/register"),
    ("POST", "/api/v1/auth/login"),
}
SIGNED = "/api/v1/odoo-integration/"  # authenticated by HMAC signature instead (tested separately)


def _concrete(path: str) -> str:
    return re.sub(r"\{(\w+)\}", lambda m: "1" if m.group(1) in {"role_id", "order_id"} else str(uuid.uuid4()), path)


def _routes(app):
    """Every (METHOD, path) of the API, read from the OpenAPI schema: it is complete even though
    FastAPI wraps included routers (app.routes does not list their routes individually)."""
    for path, operations in app.openapi()["paths"].items():
        for method in operations:
            if method.upper() in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                yield method.upper(), path


async def make_user(session, email, role):
    role_obj = (await session.execute(select(Role).where(Role.name == role))).scalar_one()
    user = User(email=email, password_hash=hash_password(PASSWORD), full_name=email)
    user.roles.append(role_obj)
    session.add(user)
    await session.commit()
    return user


async def test_every_non_public_endpoint_rejects_anonymous_requests(api_client):
    checked = []
    for method, path in _routes(api_client.app):
        if (method, path) in PUBLIC or path.startswith(SIGNED):
            continue
        response = await api_client.request(method, _concrete(path), json={})
        checked.append((method, path))
        assert response.status_code == 401, f"{method} {path} answered {response.status_code} to an anonymous request"
    assert len(checked) >= 30  # the sweep really covered the API (guards against an empty route table)


async def test_every_signed_endpoint_rejects_unsigned_requests(api_client):
    api_client.app.state.settings = api_client.app.state.settings.model_copy(update={"odoo_integration_shared_secret": "s"})
    signed = [(m, p) for m, p in _routes(api_client.app) if p.startswith(SIGNED)]

    assert len(signed) >= 4
    for method, path in signed:
        assert (await api_client.request(method, _concrete(path))).status_code == 401, f"{method} {path}"


async def test_an_employee_token_cannot_reach_privileged_endpoints(api_client, session):
    employee = await make_user(session, "emp@example.com", "employee")
    login = await api_client.post("/api/v1/auth/login", json={"email": employee.email, "password": PASSWORD})
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    privileged = [
        ("GET", "/api/v1/users"), ("PUT", f"/api/v1/users/{uuid.uuid4()}/roles"), ("PATCH", f"/api/v1/users/{uuid.uuid4()}"),
        ("PUT", "/api/v1/roles/1/permissions"), ("POST", "/api/v1/documents"), ("DELETE", f"/api/v1/documents/{uuid.uuid4()}"),
        ("POST", "/api/v1/extractions"), ("GET", "/api/v1/integrations/odoo/credentials"),
        ("GET", "/api/v1/integrations/odoo/logs"), ("POST", f"/api/v1/knowledge/index/{uuid.uuid4()}"),
        ("POST", f"/api/v1/agent/approvals/{uuid.uuid4()}/decision"),
    ]  # fmt: skip

    for method, path in privileged:
        response = await api_client.request(method, path, headers=headers, json={})
        assert response.status_code == 403, f"{method} {path} -> {response.status_code}"


async def test_error_responses_never_leak_internals(api_client):
    probes = [
        await api_client.get("/api/v1/users/not-a-uuid", headers={"Authorization": "Bearer x"}),
        await api_client.post("/api/v1/auth/login", content=b"{broken json"),
        await api_client.get("/no/such/route"),
        await api_client.post("/api/v1/auth/login", json={"email": "a@b.co", "password": "x" * 5000}),
    ]
    for response in probes:
        text = response.text
        assert "Traceback" not in text and "site-packages" not in text and "sqlalchemy" not in text.lower()
        assert response.headers["content-type"].startswith("application/json")
        assert "request_id" in text


async def test_login_does_not_reveal_whether_an_email_exists(api_client, session):
    await make_user(session, "real@example.com", "employee")

    wrong_password = await api_client.post("/api/v1/auth/login", json={"email": "real@example.com", "password": "nope-nope-nope"})
    unknown_user = await api_client.post("/api/v1/auth/login", json={"email": "ghost@example.com", "password": "nope-nope-nope"})

    assert wrong_password.status_code == unknown_user.status_code == 401
    assert wrong_password.json()["error"]["message"] == unknown_user.json()["error"]["message"]


async def test_usage_endpoints_scope_data_to_the_caller(api_client, session):
    alice = await make_user(session, "alice@example.com", "sales")
    manager = await make_user(session, "mgr@example.com", "manager")
    for user, tokens in ((alice, 100), (manager, 7)):
        execution = AIExecution(request_id="r", user_id=user.id, feature="agent", provider="fake", status="success")
        session.add(execution)
        await session.flush()
        session.add(AIUsageLog(execution_id=execution.id, user_id=user.id, model="fake", input_tokens=tokens, output_tokens=tokens))
    await session.commit()

    async def headers(user):
        r = await api_client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
        return {"Authorization": f"Bearer {r.json()['access_token']}"}

    mine = (await api_client.get("/api/v1/ai/usage", headers=await headers(alice))).json()
    everyone = (await api_client.get("/api/v1/ai/usage", params={"everyone": "true"}, headers=await headers(manager))).json()
    forbidden = await api_client.get("/api/v1/ai/usage", params={"everyone": "true"}, headers=await headers(alice))

    assert (mine["input_tokens"], mine["output_tokens"]) == (100, 100) and mine["by_user"] is None
    assert mine["estimated_cost"] is None  # no price configured for "fake": unknown, not zero
    assert everyone["input_tokens"] == 107 and len(everyone["by_user"]) == 2
    assert forbidden.status_code == 403
    execs = (await api_client.get("/api/v1/ai/executions", headers=await headers(alice))).json()
    assert len(execs) == 1 and execs[0]["feature"] == "agent"
