"""Concrete tools. Each one is a thin, typed wrapper over the Business Gateway or the
knowledge service: no business logic, no calculations, no direct data access."""

from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy import select

from app.ai.rag.service import passage_dicts
from app.ai.tools.registry import Tool, ToolContext, ToolRegistry
from app.core.exceptions import NotFoundError
from app.core.permissions import PermissionCode as P
from app.integrations.gateway import BusinessGateway
from app.integrations.odoo.errors import OdooNotLinkedError
from app.integrations.schemas import QuotationLineInput
from app.modules.documents.models import Document
from app.modules.documents.repository import visible_to


def _gw(ctx: ToolContext) -> BusinessGateway:
    if ctx.gateway is None:
        raise OdooNotLinkedError("The user has not linked an Odoo account yet")
    return ctx.gateway


def _dump(value: Any) -> Any:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if isinstance(value, list):
        return [_dump(v) for v in value]
    return value


class Query(BaseModel):
    query: str = Field(min_length=1, max_length=200, description="Text to search for")
    limit: int = Field(default=10, ge=1, le=20)


class CustomerId(BaseModel):
    customer_id: int = Field(gt=0)


class ProductPriceParams(BaseModel):
    product_id: int = Field(gt=0)
    partner_id: int | None = Field(default=None, gt=0, description="Customer, to apply their pricelist")
    quantity: float = Field(default=1.0, gt=0, le=1_000_000)


class ProductId(BaseModel):
    product_id: int = Field(gt=0)


class LowStockParams(BaseModel):
    threshold: float | None = Field(
        default=None, ge=0, description="Only products with on-hand quantity at or below this. Omit to use reordering rules."
    )
    limit: int = Field(default=20, ge=1, le=50)


class MovesParams(BaseModel):
    product_id: int = Field(gt=0)
    limit: int = Field(default=20, ge=1, le=50)


class TransfersParams(BaseModel):
    query: str | None = Field(default=None, max_length=100, description="Reference, origin or partner name")
    state: str | None = Field(default=None, description="draft, waiting, confirmed, assigned, done or cancel")
    limit: int = Field(default=20, ge=1, le=50)


class OrdersParams(BaseModel):
    query: str | None = Field(default=None, max_length=100)
    partner_id: int | None = Field(default=None, gt=0)
    state: str | None = Field(default=None, description="draft, sent, sale or cancel")
    limit: int = Field(default=20, ge=1, le=50)


class OrderId(BaseModel):
    order_id: int = Field(gt=0)


class CreateQuotation(BaseModel):
    partner_id: int = Field(gt=0, description="Odoo customer id (from search_customers)")
    lines: list[QuotationLineInput] = Field(min_length=1, max_length=50)


class UpdateQuotation(BaseModel):
    order_id: int = Field(gt=0)
    lines: list[QuotationLineInput] = Field(
        min_length=1, max_length=50, description="The COMPLETE new list of lines; replaces the existing ones"
    )


class DocSearch(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    top_k: int = Field(default=5, ge=1, le=10)


class DocumentIdParam(BaseModel):
    document_id: str = Field(min_length=36, max_length=36)


async def _search_customers(ctx: ToolContext, p: Query) -> Any:
    return _dump(await _gw(ctx).search_customers(p.query, p.limit))


async def _get_customer(ctx: ToolContext, p: CustomerId) -> Any:
    return _dump(await _gw(ctx).get_customer(p.customer_id))


async def _search_products(ctx: ToolContext, p: Query) -> Any:
    return _dump(await _gw(ctx).search_products(p.query, p.limit))


async def _get_product_price(ctx: ToolContext, p: ProductPriceParams) -> Any:
    return _dump(await _gw(ctx).get_product_price(p.product_id, p.partner_id, p.quantity))


async def _get_stock(ctx: ToolContext, p: ProductId) -> Any:
    return _dump(await _gw(ctx).get_stock(p.product_id))


async def _search_locations(ctx: ToolContext, p: Query) -> Any:
    return _dump(await _gw(ctx).search_locations(p.query, p.limit))


async def _low_stock(ctx: ToolContext, p: LowStockParams) -> Any:
    return _dump(await _gw(ctx).low_stock(p.threshold, p.limit))


async def _stock_moves(ctx: ToolContext, p: MovesParams) -> Any:
    return _dump(await _gw(ctx).stock_moves(p.product_id, p.limit))


async def _search_transfers(ctx: ToolContext, p: TransfersParams) -> Any:
    return _dump(await _gw(ctx).search_transfers(p.query, p.state, p.limit))


async def _search_orders(ctx: ToolContext, p: OrdersParams) -> Any:
    return _dump(await _gw(ctx).search_orders(p.query, p.partner_id, p.state, p.limit))


async def _get_order(ctx: ToolContext, p: OrderId) -> Any:
    return _dump(await _gw(ctx).get_order(p.order_id))


async def _create_quotation(ctx: ToolContext, p: CreateQuotation) -> Any:
    # The idempotency key is the approval id, so re-running an approved action cannot duplicate.
    assert ctx.idempotency_key, "sensitive tools run only from an approval"
    return _dump(await _gw(ctx).create_draft_quotation(p.partner_id, p.lines, ctx.idempotency_key))


async def _update_quotation(ctx: ToolContext, p: UpdateQuotation) -> Any:
    return _dump(await _gw(ctx).update_draft_quotation(p.order_id, p.lines))


async def _search_documents(ctx: ToolContext, p: DocSearch) -> Any:
    async with ctx.session_factory() as session:
        user = ctx.user
        chunks = await ctx.knowledge.search(
            session, user, p.query, top_k=p.top_k, request_id=ctx.request_id,
            can_manage_all=P.DOCUMENT_MANAGE.value in user.permission_codes,
            odoo_access_check=ctx.odoo_access_check,
        )  # fmt: skip
    return passage_dicts(chunks)


async def _document_info(ctx: ToolContext, p: DocumentIdParam) -> Any:
    import uuid

    try:
        document_id = uuid.UUID(p.document_id)
    except ValueError:
        raise NotFoundError("Document not found") from None
    async with ctx.session_factory() as session:
        condition = visible_to(ctx.user, P.DOCUMENT_MANAGE.value in ctx.user.permission_codes)
        document = (
            await session.execute(select(Document).where(Document.id == document_id, condition))
        ).scalar_one_or_none()
        if document is None:
            raise NotFoundError("Document not found")  # same answer whether hidden or missing
        return {
            "id": str(document.id), "filename": document.original_filename, "mime_type": document.mime_type,
            "size_bytes": document.size_bytes, "category": document.category,
            "visibility": document.visibility, "indexed": document.processing_status == "ready",
            "created_at": document.created_at.isoformat(),
        }  # fmt: skip


def _lines_text(lines: list[QuotationLineInput]) -> str:
    return ", ".join(f"{ln.quantity:g} x product #{ln.product_id}" for ln in lines)


def build_registry() -> ToolRegistry:
    reg = ToolRegistry()
    odoo = (P.ODOO_USE,)
    for name, desc, params, handler in (
        ("search_customers", "Search customers/partners in Odoo by name, email or tax code.", Query, _search_customers),
        ("get_customer", "Get one customer by Odoo id.", CustomerId, _get_customer),
        ("search_products", "Search products by name or internal reference.", Query, _search_products),
        ("get_product_price", "Get the unit price Odoo computes for a product, optionally for a customer and quantity.", ProductPriceParams, _get_product_price),
        ("check_stock", "Get stock quantities of a product: on_hand, reserved, free and forecasted are DIFFERENT numbers.", ProductId, _get_stock),
        ("search_locations", "Search internal warehouse locations by name.", Query, _search_locations),
        ("find_low_stock", "List products running low (below reordering minimum, or at/below a threshold).", LowStockParams, _low_stock),
        ("get_stock_movements", "Recent completed stock movements of a product.", MovesParams, _stock_moves),
        ("search_transfers", "Search inventory transfers (pickings) by reference/partner and state.", TransfersParams, _search_transfers),
        ("search_orders", "Search sales orders / quotations.", OrdersParams, _search_orders),
        ("get_order", "Get a sales order with its lines and Odoo-computed totals.", OrderId, _get_order),
    ):  # fmt: skip
        reg.register(Tool(name, desc, params, handler, odoo))
    reg.register(Tool(
        "create_draft_quotation",
        "Create a DRAFT quotation in Odoo for a customer. Needs human approval. Odoo computes prices, taxes and totals; only product ids and quantities are sent.",
        CreateQuotation, _create_quotation, odoo, sensitive=True,
        summarize=lambda p: f"Create a draft quotation for customer #{p.partner_id}: {_lines_text(p.lines)}",
    ))  # fmt: skip
    reg.register(Tool(
        "update_draft_quotation",
        "Replace the lines of an existing DRAFT quotation. Needs human approval. Cannot change confirmed orders.",
        UpdateQuotation, _update_quotation, odoo, sensitive=True,
        summarize=lambda p: f"Replace the lines of quotation #{p.order_id} with: {_lines_text(p.lines)}",
    ))  # fmt: skip
    reg.register(Tool("search_documents", "Search the company knowledge base the user is allowed to read.", DocSearch, _search_documents, (P.AI_CHAT,)))
    reg.register(Tool("get_document_information", "Get metadata of a document the user can read.", DocumentIdParam, _document_info, (P.DOCUMENT_READ,)))
    return reg
