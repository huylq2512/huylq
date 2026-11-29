"""Data returned by the business gateway.

Plain, explicit DTOs: the rest of the platform (agent tools, MCP, REST) never sees raw Odoo
records. Every number is computed by Odoo; nothing here is calculated by FastAPI or the AI.
"""

from pydantic import BaseModel, Field


class CustomerSummary(BaseModel):
    id: int
    name: str
    email: str | None = None
    phone: str | None = None
    vat: str | None = None
    city: str | None = None
    country: str | None = None
    is_company: bool = False


class ProductSummary(BaseModel):
    id: int
    name: str
    default_code: str | None = None
    list_price: float
    uom: str | None = None
    type: str | None = None
    is_storable: bool = False


class ProductPrice(BaseModel):
    product_id: int
    quantity: float
    unit_price: float
    currency: str | None = None
    pricelist_id: int | None = None
    pricelist_name: str | None = None
    # "pricelist": computed by Odoo's pricelist engine through the addon.
    # "list_price_fallback": the addon is not installed; this is the product's public price.
    source: str


class LocationStock(BaseModel):
    location: str
    quantity: float
    reserved: float


class StockInfo(BaseModel):
    """The four quantities are DIFFERENT things and must never be treated as interchangeable.

    on_hand:     physically in internal locations (stock.quant quantity)
    reserved:    on hand but already promised to outgoing moves
    free:        on_hand - reserved = what can still be promised
    forecasted:  on_hand + incoming - outgoing (virtual_available)
    """

    product_id: int
    product: str
    uom: str | None = None
    on_hand: float
    reserved: float
    free: float
    forecasted: float
    incoming: float
    outgoing: float
    by_location: list[LocationStock] = Field(default_factory=list)


class LowStockItem(BaseModel):
    product_id: int
    product: str
    location: str | None = None
    on_hand: float
    forecasted: float
    min_qty: float | None = None
    max_qty: float | None = None
    to_order: float | None = None


class StockMoveInfo(BaseModel):
    id: int
    reference: str | None = None
    product: str
    from_location: str | None = None
    to_location: str | None = None
    quantity: float
    state: str
    date: str | None = None


class PickingInfo(BaseModel):
    id: int
    name: str
    partner: str | None = None
    state: str
    scheduled_date: str | None = None
    picking_type: str | None = None
    origin: str | None = None


class LocationInfo(BaseModel):
    id: int
    name: str
    usage: str
    warehouse: str | None = None


class OrderLine(BaseModel):
    id: int
    product_id: int | None = None
    description: str
    quantity: float
    unit_price: float
    subtotal: float
    total: float


class Order(BaseModel):
    id: int
    name: str
    state: str
    partner_id: int | None = None
    partner: str | None = None
    date_order: str | None = None
    amount_untaxed: float
    amount_tax: float
    amount_total: float
    currency: str | None = None
    client_order_ref: str | None = None
    lines: list[OrderLine] = Field(default_factory=list)


class QuotationLineInput(BaseModel):
    product_id: int = Field(gt=0)
    quantity: float = Field(gt=0, le=1_000_000)
