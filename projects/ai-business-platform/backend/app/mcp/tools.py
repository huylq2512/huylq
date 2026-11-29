"""MCP tools and resources. They reuse the SAME tool registry, handlers, gateway, permission
checks, guardrails and logging as the REST/agent paths: there is no second implementation of
business operations here.

Identity: the MCP client sends a platform bearer token; the SDK's token verifier validates it
and exposes it through `get_access_token()`. Every call then runs as THAT user, with their
platform permissions and their own Odoo credentials (so Odoo ACLs and record rules apply).
"""

import asyncio
import json
import logging
import uuid
from typing import Any

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import ValidationError

from app.ai.agents.runtime import AgentService
from app.ai.guardrails.limits import AIGuard
from app.ai.monitoring.models import AIToolExecution
from app.ai.monitoring.service import AIMonitor
from app.ai.rag.service import KnowledgeService
from app.ai.tools.registry import ToolContext, ToolRegistry
from app.core.exceptions import AppError
from app.integrations.odoo.factory import gateway_for_user
from app.integrations.schemas import QuotationLineInput
from app.modules.users.models import User
from app.modules.users.repository import UserRepository

logger = logging.getLogger(__name__)


class McpRuntime:
    def __init__(self, state: Any) -> None:
        self._s = state  # the FastAPI app.state: resources are read lazily so tests can swap them

    async def _user(self) -> User:
        token = get_access_token()
        if token is None or not token.subject:
            raise ToolError("Not authenticated")
        async with self._s.session_factory() as session:
            user = await UserRepository(session).get_by_id(uuid.UUID(token.subject))
        if user is None or not user.is_active:
            raise ToolError("Not authenticated")
        return user

    async def call(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        user = await self._user()
        registry: ToolRegistry = self._s.tool_registry
        guard: AIGuard = self._s.ai_guard
        monitor: AIMonitor = self._s.monitor
        agent: AgentService = self._s.agent_service
        request_id = uuid.uuid4().hex

        try:
            await guard.check("mcp", user.id)
        except AppError as exc:
            raise ToolError(exc.message) from None

        tool = registry.get(tool_name)
        if tool is None or tool not in registry.allowed_for(user):
            raise ToolError("You do not have permission to use this tool")
        try:
            params = tool.params.model_validate(arguments)
        except ValidationError as exc:
            raise ToolError("Invalid arguments: " + "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()[:5])) from None

        started = asyncio.get_running_loop().time()
        status, error, result = "success", None, None
        async with monitor.execution("mcp", user.id, request_id) as run:
            try:
                if tool.sensitive:
                    approval = await agent.propose_action(user, tool, params, run.id)
                    status = "pending_approval"
                    run.status = "pending_approval"
                    result = {
                        "status": "pending_approval",
                        "approval_id": str(approval.id),
                        "action_hash": approval.action_hash,
                        "summary": approval.summary,
                        "expires_at": approval.expires_at.isoformat(),
                        "message": "Nothing has been changed. A human must approve this action in the platform "
                        "(POST /api/v1/agent/approvals/{approval_id}/decision with the action_hash).",
                    }
                else:
                    gateway = await gateway_for_user(
                        client=self._s.odoo_client, cipher=self._s.cipher,
                        session_factory=self._s.session_factory, user=user, correlation_id=request_id,
                    )  # fmt: skip
                    knowledge: KnowledgeService = self._s.knowledge_service
                    ctx = ToolContext(
                        user=user, request_id=request_id, session_factory=self._s.session_factory,
                        knowledge=knowledge, gateway=gateway, odoo_access_check=None,
                    )  # fmt: skip
                    if gateway is not None:
                        from app.api.dependencies import make_odoo_access_check

                        ctx.odoo_access_check = make_odoo_access_check(gateway)
                    result = await asyncio.wait_for(tool.handler(ctx, params), timeout=self._s.settings.agent_tool_timeout_seconds)
            except AppError as exc:
                status, error = "error", exc.message
                raise ToolError(exc.message) from None
            except TimeoutError:
                status, error = "error", "timeout"
                raise ToolError("The operation timed out") from None
            except ToolError:
                raise
            except Exception:
                status, error = "error", "internal error"
                logger.exception("mcp_tool_crashed", extra={"tool": tool_name})
                raise ToolError("The tool failed unexpectedly") from None
            finally:
                async with self._s.session_factory() as session:
                    session.add(AIToolExecution(
                        execution_id=run.id, tool_name=f"mcp:{tool_name}", arguments=params.model_dump(mode="json"),
                        result={"summary": json.dumps(result, default=str)[:500]} if result is not None else None,
                        status=status, error=error,
                        duration_ms=int((asyncio.get_running_loop().time() - started) * 1000),
                    ))  # fmt: skip
                    await session.commit()
        return result if isinstance(result, dict) else {"result": result}


def register_tools(mcp: MCPServer, rt: McpRuntime) -> None:
    @mcp.tool(name="odoo_search_customers", description="Search Odoo customers by name, email or tax code.")
    async def odoo_search_customers(query: str, limit: int = 10) -> dict[str, Any]:
        return await rt.call("search_customers", {"query": query, "limit": limit})

    @mcp.tool(name="odoo_get_customer", description="Get one Odoo customer by id.")
    async def odoo_get_customer(customer_id: int) -> dict[str, Any]:
        return await rt.call("get_customer", {"customer_id": customer_id})

    @mcp.tool(name="odoo_search_products", description="Search Odoo products by name or internal reference.")
    async def odoo_search_products(query: str, limit: int = 10) -> dict[str, Any]:
        return await rt.call("search_products", {"query": query, "limit": limit})

    @mcp.tool(name="odoo_get_product_price", description="Unit price computed by Odoo's pricelist engine.")
    async def odoo_get_product_price(product_id: int, partner_id: int | None = None, quantity: float = 1.0) -> dict[str, Any]:
        return await rt.call("get_product_price", {"product_id": product_id, "partner_id": partner_id, "quantity": quantity})

    @mcp.tool(name="odoo_check_inventory", description="Stock of a product: on_hand, reserved, free and forecasted are different numbers.")
    async def odoo_check_inventory(product_id: int) -> dict[str, Any]:
        return await rt.call("check_stock", {"product_id": product_id})

    @mcp.tool(name="odoo_search_orders", description="Search sales orders / quotations.")
    async def odoo_search_orders(query: str | None = None, partner_id: int | None = None, state: str | None = None, limit: int = 20) -> dict[str, Any]:
        return await rt.call("search_orders", {"query": query, "partner_id": partner_id, "state": state, "limit": limit})

    @mcp.tool(name="odoo_get_order", description="Get a sales order with lines and Odoo-computed totals.")
    async def odoo_get_order(order_id: int) -> dict[str, Any]:
        return await rt.call("get_order", {"order_id": order_id})

    @mcp.tool(
        name="odoo_create_draft_quotation",
        description="PROPOSE a draft quotation. Nothing is created until a human approves it in the platform; returns an approval id.",
    )
    async def odoo_create_draft_quotation(partner_id: int, lines: list[QuotationLineInput]) -> dict[str, Any]:
        return await rt.call("create_draft_quotation", {"partner_id": partner_id, "lines": [ln.model_dump() for ln in lines]})

    @mcp.tool(name="search_documents", description="Semantic search over the company documents the authenticated user may read.")
    async def search_documents(query: str, top_k: int = 5) -> dict[str, Any]:
        return await rt.call("search_documents", {"query": query, "top_k": top_k})


def register_resources(mcp: MCPServer, rt: McpRuntime) -> None:
    async def _json(tool: str, args: dict[str, Any]) -> str:
        return json.dumps(await rt.call(tool, args), ensure_ascii=False, default=str)

    @mcp.resource("odoo://customers/{customer_id}", name="customer", description="Customer information", mime_type="application/json")
    async def customer(customer_id: int) -> str:
        return await _json("get_customer", {"customer_id": customer_id})

    @mcp.resource("odoo://products/{product_id}", name="product", description="Product stock information", mime_type="application/json")
    async def product(product_id: int) -> str:
        return await _json("check_stock", {"product_id": product_id})

    @mcp.resource("odoo://orders/{order_id}", name="order", description="Order information", mime_type="application/json")
    async def order(order_id: int) -> str:
        return await _json("get_order", {"order_id": order_id})

    @mcp.resource("kb://documents/{document_id}", name="document", description="Metadata of an authorised knowledge document", mime_type="application/json")
    async def document(document_id: str) -> str:
        return await _json("get_document_information", {"document_id": document_id})
