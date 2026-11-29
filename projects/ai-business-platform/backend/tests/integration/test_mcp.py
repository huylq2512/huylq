import json
import uuid

import pytest
from sqlalchemy import select

from app.ai.monitoring.models import AIExecution, AIToolExecution, ApprovalRequest
from app.api.dependencies import get_optional_gateway
from app.core.security import hash_password
from app.modules.auth.models import Role
from app.modules.users.models import User
from tests.integration.test_agent_api import StubGateway

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

PASSWORD = "S3cure-password!"
MCP = "/mcp/"
HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


async def make_user(session, email, role):
    role_obj = (await session.execute(select(Role).where(Role.name == role))).scalar_one()
    user = User(email=email, password_hash=hash_password(PASSWORD), full_name=email)
    user.roles.append(role_obj)
    session.add(user)
    await session.commit()
    return user


async def token(client, user) -> str:
    r = await client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    return r.json()["access_token"]


async def rpc(client, method, params=None, bearer=None, id_=1):
    headers = dict(HEADERS)
    if bearer:
        headers["Authorization"] = f"Bearer {bearer}"
    body = {"jsonrpc": "2.0", "id": id_, "method": method, **({"params": params} if params is not None else {})}
    return await client.post(MCP, headers=headers, content=json.dumps(body))


async def call_tool(client, name, arguments, bearer):
    r = await rpc(client, "tools/call", {"name": name, "arguments": arguments}, bearer)
    assert r.status_code == 200, r.text
    return r.json()["result"]


@pytest.fixture
def gateway(api_client, monkeypatch):
    stub = StubGateway()

    async def fake_gateway_for_user(**kwargs):
        return stub

    monkeypatch.setattr("app.mcp.tools.gateway_for_user", fake_gateway_for_user)
    api_client.app.dependency_overrides[get_optional_gateway] = lambda: stub  # for the REST approval step
    yield stub
    api_client.app.dependency_overrides.clear()


@pytest.fixture
async def sales(api_client, session):
    user = await make_user(session, "sales@example.com", "sales")
    return user, await token(api_client, user)


# --- authentication ----------------------------------------------------------------------


async def test_requests_without_a_valid_token_are_rejected(api_client, sales):
    assert (await rpc(api_client, "tools/list")).status_code == 401
    assert (await rpc(api_client, "tools/list", bearer="garbage")).status_code == 401


async def test_revoked_tokens_stop_working_on_mcp_too(api_client, sales):
    assert (await rpc(api_client, "tools/list", bearer=sales[1])).status_code == 200
    await api_client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {sales[1]}"})

    assert (await rpc(api_client, "tools/list", bearer=sales[1])).status_code == 401


async def test_disabled_users_are_rejected(api_client, sales, session):
    user = (await session.execute(select(User))).scalar_one()
    user.is_active = False
    await session.commit()

    result = await call_tool(api_client, "odoo_search_customers", {"query": "A"}, sales[1])

    assert result["isError"] is True and "Not authenticated" in json.dumps(result)


# --- discovery ---------------------------------------------------------------------------


async def test_tools_and_resources_are_listed_and_nothing_else(api_client, sales):
    tools = (await rpc(api_client, "tools/list", bearer=sales[1])).json()["result"]["tools"]
    templates = (await rpc(api_client, "resources/templates/list", bearer=sales[1])).json()["result"]["resourceTemplates"]

    assert {t["name"] for t in tools} == {
        "odoo_search_customers", "odoo_get_customer", "odoo_search_products", "odoo_get_product_price",
        "odoo_check_inventory", "odoo_search_orders", "odoo_get_order", "odoo_create_draft_quotation", "search_documents",
    }  # fmt: skip
    assert all(t["inputSchema"]["type"] == "object" for t in tools)
    assert {t["uriTemplate"] for t in templates} == {
        "odoo://customers/{customer_id}", "odoo://products/{product_id}", "odoo://orders/{order_id}", "kb://documents/{document_id}",
    }  # fmt: skip


# --- execution ---------------------------------------------------------------------------


async def test_tools_run_as_the_authenticated_user_and_are_logged(api_client, sales, gateway, session):
    result = await call_tool(api_client, "odoo_search_customers", {"query": "ABC"}, sales[1])

    assert result.get("isError") in (False, None)
    payload = result.get("structuredContent") or json.loads(result["content"][0]["text"])
    assert payload["result"][0]["name"] == "ABC Company"
    assert gateway.calls == [("search_customers", "ABC")]
    execution = (await session.execute(select(AIExecution))).scalar_one()
    tool = (await session.execute(select(AIToolExecution))).scalar_one()
    assert (execution.feature, execution.status, execution.user_id) == ("mcp", "success", sales[0].id)
    assert (tool.tool_name, tool.status) == ("mcp:search_customers", "success")


async def test_users_without_permission_cannot_use_odoo_tools(api_client, session, gateway):
    employee = await make_user(session, "emp@example.com", "employee")

    result = await call_tool(api_client, "odoo_search_customers", {"query": "A"}, await token(api_client, employee))

    assert result["isError"] is True and "permission" in json.dumps(result)
    assert gateway.calls == []


async def test_invalid_arguments_are_rejected_before_reaching_odoo(api_client, sales, gateway):
    bad_type = await rpc(api_client, "tools/call", {"name": "odoo_get_customer", "arguments": {"customer_id": "abc"}}, sales[1])
    bad_value = await call_tool(api_client, "odoo_check_inventory", {"product_id": -1}, sales[1])
    unknown = await rpc(api_client, "tools/call", {"name": "drop_database", "arguments": {}}, sales[1])

    assert "error" in bad_type.json() or bad_type.json()["result"]["isError"]
    assert bad_value["isError"] is True
    assert "error" in unknown.json() or unknown.json()["result"]["isError"]
    assert gateway.calls == []


async def test_creating_a_quotation_over_mcp_only_proposes_it(api_client, sales, gateway, session):
    result = await call_tool(api_client, "odoo_create_draft_quotation", {"partner_id": 1, "lines": [{"product_id": 5, "quantity": 2}]}, sales[1])

    payload = result.get("structuredContent") or json.loads(result["content"][0]["text"])
    assert payload["status"] == "pending_approval" and len(payload["action_hash"]) == 64
    assert gateway.calls == []  # nothing happened in Odoo
    approval = (await session.execute(select(ApprovalRequest))).scalar_one()
    assert approval.status == "pending" and approval.conversation_id is None

    # A human approves through the REST API, bound to the exact hash; only then it executes, once.
    decision = await api_client.post(
        f"/api/v1/agent/approvals/{payload['approval_id']}/decision",
        headers={"Authorization": f"Bearer {sales[1]}"},
        json={"approve": True, "action_hash": payload["action_hash"]},
    )
    assert decision.status_code == 200 and decision.json()["status"] == "completed"
    assert gateway.calls == [("create_draft_quotation", 1, uuid.UUID(payload["approval_id"]).hex)]


async def test_odoo_failures_become_tool_errors_without_leaking_details(api_client, sales, gateway):
    from app.integrations.odoo.errors import OdooAccessError

    gateway.fail["search_customers"] = OdooAccessError("You are not allowed to see customers")

    result = await call_tool(api_client, "odoo_search_customers", {"query": "A"}, sales[1])

    assert result["isError"] is True and "not allowed" in json.dumps(result) and "Traceback" not in json.dumps(result)


async def test_mcp_calls_are_rate_limited(api_client, sales, gateway, monkeypatch):
    from app.ai.guardrails.limits import AIGuard, QuotaGuard, RateLimiter

    monkeypatch.setattr("app.ai.guardrails.limits.time.time", lambda: 1_700_000_010.0)  # no window rollover
    state = api_client.app.state
    state.ai_guard = AIGuard(RateLimiter(state.redis, 2), QuotaGuard(state.monitor, 10**9))

    results = [await call_tool(api_client, "odoo_search_customers", {"query": "A"}, sales[1]) for _ in range(3)]

    assert [bool(r.get("isError")) for r in results] == [False, False, True]
    assert "Too many" in json.dumps(results[2])


async def test_resources_are_read_through_the_same_checks(api_client, sales, gateway, session):
    r = await rpc(api_client, "resources/read", {"uri": "odoo://customers/1"}, sales[1])

    assert r.status_code == 200, r.text
    content = r.json()["result"]["contents"][0]
    assert content["mimeType"] == "application/json"
    assert json.loads(content["text"])["name"] == "ABC Company"
    assert gateway.calls == [("get_customer", 1)]


async def test_resources_are_denied_without_permission(api_client, session, gateway):
    employee = await make_user(session, "emp@example.com", "employee")

    r = await rpc(api_client, "resources/read", {"uri": "odoo://customers/1"}, await token(api_client, employee))

    assert "ABC Company" not in r.text and gateway.calls == []
