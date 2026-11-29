"""The Business Gateway interface: the ONLY way the platform reads or changes business data.

Agent tools, MCP tools and REST endpoints depend on this Protocol, never on Odoo directly.
Implementations must delegate every calculation and every validation to the system of record.
There is deliberately no generic "call any model/method" operation: the AI cannot reach
anything that is not listed here.
"""

from typing import Protocol

from app.integrations.schemas import (
    CustomerSummary,
    LocationInfo,
    LowStockItem,
    Order,
    PickingInfo,
    ProductPrice,
    ProductSummary,
    QuotationLineInput,
    StockInfo,
    StockMoveInfo,
)


class BusinessGateway(Protocol):
    async def search_customers(self, query: str, limit: int = 10) -> list[CustomerSummary]: ...

    async def get_customer(self, customer_id: int) -> CustomerSummary: ...

    async def search_products(self, query: str, limit: int = 10) -> list[ProductSummary]: ...

    async def get_product_price(
        self, product_id: int, partner_id: int | None = None, quantity: float = 1.0
    ) -> ProductPrice: ...

    async def get_stock(self, product_id: int) -> StockInfo: ...

    async def search_locations(self, query: str, limit: int = 10) -> list[LocationInfo]: ...

    async def low_stock(
        self, threshold: float | None = None, limit: int = 20
    ) -> list[LowStockItem]: ...

    async def stock_moves(self, product_id: int, limit: int = 20) -> list[StockMoveInfo]: ...

    async def search_transfers(
        self, query: str | None = None, state: str | None = None, limit: int = 20
    ) -> list[PickingInfo]: ...

    async def search_orders(
        self,
        query: str | None = None,
        partner_id: int | None = None,
        state: str | None = None,
        limit: int = 20,
    ) -> list[Order]: ...

    async def get_order(self, order_id: int) -> Order: ...

    async def readable_attachment_ids(self, attachment_ids: list[int]) -> set[int]:
        """Which of these attachments may THIS user read? Odoo decides (ACL + record rules)."""
        ...

    async def create_draft_quotation(
        self,
        partner_id: int,
        lines: list[QuotationLineInput],
        idempotency_key: str,
    ) -> Order: ...

    async def update_draft_quotation(
        self, order_id: int, lines: list[QuotationLineInput]
    ) -> Order: ...
