"""Credential linking and logging with a stubbed Odoo (no real Odoo needed)."""

import json

import httpx
import pytest
from cryptography.fernet import Fernet
from sqlalchemy import select, text

from app.core.security import hash_password
from app.integrations.odoo.client import OdooClient
from app.integrations.odoo.credentials import SecretCipher
from app.modules.auth.models import Role
from app.modules.integration.models import IntegrationLog, OdooCredential
from app.modules.users.models import User

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

PASSWORD = "S3cure-password!"
BASE = "/api/v1/integrations/odoo"


def fake_odoo(valid_secret="good-key", uid=9):
    def handler(request: httpx.Request) -> httpx.Response:
        params = json.loads(request.content)["params"]
        if params["service"] == "common":
            _, login, secret, _ = params["args"]
            return httpx.Response(200, json={"result": uid if secret == valid_secret else False})
        return httpx.Response(200, json={"result": [{"id": 1}]})

    return OdooClient(
        base_url="http://odoo.test", db="d", backoff_base=0,
        http=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )  # fmt: skip


@pytest.fixture
def odoo(api_client):
    api_client.app.state.odoo_client = fake_odoo()
    api_client.app.state.cipher = SecretCipher(Fernet.generate_key().decode())
    return api_client


async def make_user(session, email, role):
    role_obj = (await session.execute(select(Role).where(Role.name == role))).scalar_one()
    user = User(email=email, password_hash=hash_password(PASSWORD), full_name=email)
    user.roles.append(role_obj)
    session.add(user)
    await session.commit()
    return user


async def auth(client, user):
    r = await client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
async def sales(odoo, session):
    user = await make_user(session, "sales@example.com", "sales")
    return user, await auth(odoo, user)


async def test_link_verifies_credentials_and_stores_them_encrypted(odoo, sales, session):
    response = await odoo.put(f"{BASE}/credentials", json={"login": "alice", "secret": "good-key"}, headers=sales[1])

    assert response.status_code == 200
    assert response.json() == {"linked": True, "login": "alice", "odoo_uid": 9}
    stored = await session.scalar(text("select encrypted_secret from odoo_credentials"))
    assert stored and "good-key" not in stored


async def test_wrong_odoo_credentials_are_rejected_and_not_stored(odoo, sales, session):
    response = await odoo.put(f"{BASE}/credentials", json={"login": "alice", "secret": "bad"}, headers=sales[1])

    assert response.status_code == 424
    assert response.json()["error"]["code"] == "odoo_authentication_failed"
    assert (await session.execute(select(OdooCredential))).first() is None


async def test_status_ping_and_unlink(odoo, sales):
    assert (await odoo.get(f"{BASE}/credentials", headers=sales[1])).json() == {"linked": False, "login": None, "odoo_uid": None}
    not_linked = await odoo.get(f"{BASE}/ping", headers=sales[1])
    assert not_linked.status_code == 409 and not_linked.json()["error"]["code"] == "odoo_not_linked"

    await odoo.put(f"{BASE}/credentials", json={"login": "alice", "secret": "good-key"}, headers=sales[1])
    assert (await odoo.get(f"{BASE}/ping", headers=sales[1])).json()["odoo_uid"] == 9

    assert (await odoo.delete(f"{BASE}/credentials", headers=sales[1])).status_code == 204
    assert (await odoo.get(f"{BASE}/credentials", headers=sales[1])).json()["linked"] is False


async def test_relinking_replaces_the_stored_credentials(odoo, sales, session):
    await odoo.put(f"{BASE}/credentials", json={"login": "alice", "secret": "good-key"}, headers=sales[1])
    await odoo.put(f"{BASE}/credentials", json={"login": "alice2", "secret": "good-key"}, headers=sales[1])

    rows = (await session.execute(select(OdooCredential))).scalars().all()
    assert len(rows) == 1 and rows[0].odoo_login == "alice2"


async def test_endpoints_need_the_odoo_use_permission(odoo, session):
    employee = await make_user(session, "emp@example.com", "employee")
    headers = await auth(odoo, employee)

    assert (await odoo.get(f"{BASE}/credentials", headers=headers)).status_code == 403
    assert (await odoo.get(f"{BASE}/credentials")).status_code == 401


async def test_credentials_are_per_user(odoo, sales, session):
    other = await make_user(session, "sales2@example.com", "sales")
    other_headers = await auth(odoo, other)
    await odoo.put(f"{BASE}/credentials", json={"login": "alice", "secret": "good-key"}, headers=sales[1])

    assert (await odoo.get(f"{BASE}/credentials", headers=other_headers)).json()["linked"] is False


async def test_not_configured_returns_503_not_a_crash(api_client, session):
    api_client.app.state.odoo_client = None
    user = await make_user(session, "sales@example.com", "sales")

    response = await api_client.get(f"{BASE}/credentials", headers=await auth(api_client, user))

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "odoo_not_configured"


async def test_missing_encryption_key_returns_503_and_stores_nothing(odoo, sales, session):
    odoo.app.state.cipher = SecretCipher(None)

    response = await odoo.put(f"{BASE}/credentials", json={"login": "a", "secret": "good-key"}, headers=sales[1])

    assert response.status_code == 503
    assert (await session.execute(select(OdooCredential))).first() is None


async def test_calls_are_logged_with_correlation_id_and_visible_to_their_owner_only(odoo, sales, session):
    await odoo.put(f"{BASE}/credentials", json={"login": "alice", "secret": "good-key"}, headers=sales[1])
    other = await make_user(session, "sales2@example.com", "sales")

    mine = await odoo.get(f"{BASE}/logs", headers=sales[1])
    theirs = await odoo.get(f"{BASE}/logs", headers=await auth(odoo, other))
    wants_all = await odoo.get(f"{BASE}/logs", params={"everyone": "true"}, headers=sales[1])

    assert mine.status_code == 200 and mine.json()[0]["operation"] == "common.authenticate"
    assert mine.json()[0]["status"] == "success" and mine.json()[0]["correlation_id"]
    assert "good-key" not in mine.text
    assert theirs.json() == []
    assert wants_all.status_code == 403


async def test_manager_sees_all_logs(odoo, sales, session):
    await odoo.put(f"{BASE}/credentials", json={"login": "alice", "secret": "good-key"}, headers=sales[1])
    manager = await make_user(session, "mgr@example.com", "manager")

    response = await odoo.get(f"{BASE}/logs", params={"everyone": "true"}, headers=await auth(odoo, manager))

    assert response.status_code == 200 and len(response.json()) == 1


async def test_failed_calls_are_logged_too(odoo, sales, session):
    await odoo.put(f"{BASE}/credentials", json={"login": "alice", "secret": "bad"}, headers=sales[1])

    logs = (await session.execute(select(IntegrationLog))).scalars().all()
    assert [(log.status, log.error_code) for log in logs] == [("error", "odoo_authentication_failed")]
