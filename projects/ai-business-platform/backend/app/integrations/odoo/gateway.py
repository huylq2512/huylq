"""BusinessGateway implemented on top of Odoo 18 (JSON-RPC, acting as the real user).

Rules enforced here:
- Only the models/methods below are ever called (no generic passthrough).
- User-supplied text only ever appears as a VALUE inside an Odoo domain (never concatenated
  into code or SQL), and limits are clamped.
- Reads may be retried; writes are protected by an idempotency reference instead.
- No state transitions (no action_confirm / action_post): quotations stay drafts.
- Prices, taxes and totals are Odoo's; nothing is computed in Python.
"""

from typing import Any

from app.core.exceptions import ConflictError
from app.integrations.odoo.client import OdooClient, OdooCredentials
from app.integrations.odoo.errors import OdooNotFoundError, OdooUpstreamError, OdooValidationError
from app.integrations.schemas import (
    CustomerSummary,
    LocationInfo,
    LocationStock,
    LowStockItem,
    Order,
    OrderLine,
    PickingInfo,
    ProductPrice,
    ProductSummary,
    QuotationLineInput,
    StockInfo,
    StockMoveInfo,
)

MAX_LIMIT = 50
EDITABLE_ORDER_STATES = ("draft", "sent")
ORDER_STATES = {"draft", "sent", "sale", "cancel"}
PICKING_STATES = {"draft", "waiting", "confirmed", "assigned", "done", "cancel"}

_CUSTOMER_FIELDS = ["id", "name", "email", "phone", "vat", "city", "country_id", "is_company"]
_PRODUCT_FIELDS = ["id", "name", "default_code", "list_price", "uom_id", "type", "is_storable"]
_ORDER_FIELDS = [
    "id", "name", "state", "partner_id", "date_order", "amount_untaxed", "amount_tax",
    "amount_total", "currency_id", "client_order_ref",
]  # fmt: skip
_LINE_FIELDS = ["id", "product_id", "name", "product_uom_qty", "price_unit", "price_subtotal", "price_total"]


def _clamp(limit: int) -> int:
    return max(1, min(int(limit), MAX_LIMIT))


def _name(value: Any) -> str | None:
    """Odoo many2one values come back as [id, display_name] or False."""
    return value[1] if isinstance(value, (list, tuple)) and len(value) == 2 else None


def _id(value: Any) -> int | None:
    return value[0] if isinstance(value, (list, tuple)) and value else None


def _str(value: Any) -> str | None:
    """Odoo returns False for empty fields."""
    return value if isinstance(value, str) and value else None


class OdooGateway:
    def __init__(
        self, client: OdooClient, credentials: OdooCredentials, correlation_id: str | None = None
    ) -> None:
        self._client = client
        self._creds = credentials
        self._cid = correlation_id

    async def _call(
        self, model: str, method: str, args: list[Any], kwargs: dict[str, Any] | None = None, *,
        retry: bool = True,
    ) -> Any:  # fmt: skip
        return await self._client.call(
            self._creds, model, method, args, kwargs, retry=retry, correlation_id=self._cid
        )

    async def _search_read(
        self, model: str, domain: list[Any], fields: list[str], limit: int, order: str | None = None
    ) -> list[dict[str, Any]]:
        kwargs: dict[str, Any] = {"fields": fields, "limit": _clamp(limit)}
        if order:
            kwargs["order"] = order
        return await self._call(model, "search_read", [domain], kwargs)

    async def _read_one(self, model: str, record_id: int, fields: list[str]) -> dict[str, Any]:
        rows = await self._call(model, "read", [[record_id]], {"fields": fields})
        if not rows:
            raise OdooNotFoundError(f"{model} {record_id} not found")
        return rows[0]

    # --- customers -----------------------------------------------------------------------

    @staticmethod
    def _customer(row: dict[str, Any]) -> CustomerSummary:
        return CustomerSummary(
            id=row["id"],
            name=row["name"],
            email=_str(row.get("email")),
            phone=_str(row.get("phone")),
            vat=_str(row.get("vat")),
            city=_str(row.get("city")),
            country=_name(row.get("country_id")),
            is_company=bool(row.get("is_company")),
        )

    async def search_customers(self, query: str, limit: int = 10) -> list[CustomerSummary]:
        domain = ["|", "|", ("name", "ilike", query), ("email", "ilike", query), ("vat", "ilike", query)]
        rows = await self._search_read("res.partner", domain, _CUSTOMER_FIELDS, limit, "name")
        return [self._customer(r) for r in rows]

    async def get_customer(self, customer_id: int) -> CustomerSummary:
        return self._customer(await self._read_one("res.partner", customer_id, _CUSTOMER_FIELDS))

    # --- products ------------------------------------------------------------------------

    @staticmethod
    def _product(row: dict[str, Any]) -> ProductSummary:
        return ProductSummary(
            id=row["id"],
            name=row["name"],
            default_code=_str(row.get("default_code")),
            list_price=float(row.get("list_price") or 0.0),
            uom=_name(row.get("uom_id")),
            type=_str(row.get("type")),
            is_storable=bool(row.get("is_storable")),
        )

    async def search_products(self, query: str, limit: int = 10) -> list[ProductSummary]:
        domain = ["|", ("name", "ilike", query), ("default_code", "ilike", query)]
        rows = await self._search_read("product.product", domain, _PRODUCT_FIELDS, limit, "name")
        return [self._product(r) for r in rows]

    async def get_product_price(
        self, product_id: int, partner_id: int | None = None, quantity: float = 1.0
    ) -> ProductPrice:
        if quantity <= 0:
            raise OdooValidationError("Quantity must be positive")
        try:
            # Public method of our addon: Odoo's own pricelist engine, run with the user's rights.
            data = await self._call(
                "ai.api",
                "get_product_price",
                [],
                {"product_id": product_id, "partner_id": partner_id or False, "quantity": quantity},
            )
            return ProductPrice(
                product_id=product_id,
                quantity=quantity,
                unit_price=float(data["price"]),
                currency=_str(data.get("currency")),
                pricelist_id=data.get("pricelist_id") or None,
                pricelist_name=_str(data.get("pricelist_name")),
                source="pricelist",
            )
        except OdooUpstreamError:
            pass  # most likely the addon is not installed ("Object ai.api doesn't exist")
        product = self._product(await self._read_one("product.product", product_id, _PRODUCT_FIELDS))
        return ProductPrice(
            product_id=product_id,
            quantity=quantity,
            unit_price=product.list_price,
            source="list_price_fallback",
        )

    # --- inventory -----------------------------------------------------------------------

    async def get_stock(self, product_id: int) -> StockInfo:
        product = await self._read_one(
            "product.product",
            product_id,
            ["name", "uom_id", "qty_available", "virtual_available", "free_qty", "incoming_qty", "outgoing_qty"],
        )  # fmt: skip
        quants = await self._call(
            "stock.quant",
            "search_read",
            [[("product_id", "=", product_id), ("location_id.usage", "=", "internal")]],
            {"fields": ["location_id", "quantity", "reserved_quantity"], "limit": 200},
        )
        by_location = [
            LocationStock(
                location=_name(q["location_id"]) or "?",
                quantity=float(q["quantity"]),
                reserved=float(q["reserved_quantity"]),
            )
            for q in quants
        ]
        on_hand = float(product["qty_available"])
        reserved = sum(loc.reserved for loc in by_location)
        return StockInfo(
            product_id=product_id,
            product=product["name"],
            uom=_name(product.get("uom_id")),
            on_hand=on_hand,
            reserved=reserved,
            free=float(product["free_qty"]),  # Odoo's own free quantity, not on_hand - reserved
            forecasted=float(product["virtual_available"]),
            incoming=float(product["incoming_qty"]),
            outgoing=float(product["outgoing_qty"]),
            by_location=by_location,
        )

    async def search_locations(self, query: str, limit: int = 10) -> list[LocationInfo]:
        rows = await self._search_read(
            "stock.location",
            [("complete_name", "ilike", query), ("usage", "=", "internal")],
            ["id", "complete_name", "usage", "warehouse_id"],
            limit,
            "complete_name",
        )
        return [
            LocationInfo(
                id=r["id"], name=r["complete_name"], usage=r["usage"], warehouse=_name(r.get("warehouse_id"))
            )
            for r in rows
        ]

    async def low_stock(self, threshold: float | None = None, limit: int = 20) -> list[LowStockItem]:
        if threshold is None:
            # Products whose forecast is below the minimum of their reordering rule.
            rows = await self._search_read(
                "stock.warehouse.orderpoint",
                [],
                ["product_id", "location_id", "product_min_qty", "product_max_qty",
                 "qty_on_hand", "qty_forecast", "qty_to_order"],  # fmt: skip
                MAX_LIMIT,
            )
            items = [
                LowStockItem(
                    product_id=_id(r["product_id"]) or 0,
                    product=_name(r["product_id"]) or "?",
                    location=_name(r.get("location_id")),
                    on_hand=float(r["qty_on_hand"]),
                    forecasted=float(r["qty_forecast"]),
                    min_qty=float(r["product_min_qty"]),
                    max_qty=float(r["product_max_qty"]),
                    to_order=float(r["qty_to_order"]),
                )
                for r in rows
                if float(r["qty_forecast"]) < float(r["product_min_qty"])
            ]
            return items[: _clamp(limit)]
        rows = await self._search_read(
            "product.product",
            [("is_storable", "=", True), ("qty_available", "<=", threshold)],
            ["name", "qty_available", "virtual_available"],
            MAX_LIMIT,  # Odoo cannot ORDER BY a non-stored computed field: sort here instead
        )
        rows.sort(key=lambda r: float(r["qty_available"]))
        return [
            LowStockItem(
                product_id=r["id"],
                product=r["name"],
                on_hand=float(r["qty_available"]),
                forecasted=float(r["virtual_available"]),
            )
            for r in rows[: _clamp(limit)]
        ]

    async def stock_moves(self, product_id: int, limit: int = 20) -> list[StockMoveInfo]:
        rows = await self._search_read(
            "stock.move",
            [("product_id", "=", product_id), ("state", "=", "done")],
            ["reference", "product_id", "location_id", "location_dest_id", "quantity", "state", "date"],
            limit,
            "date desc",
        )
        return [
            StockMoveInfo(
                id=r["id"],
                reference=_str(r.get("reference")),
                product=_name(r["product_id"]) or "?",
                from_location=_name(r.get("location_id")),
                to_location=_name(r.get("location_dest_id")),
                quantity=float(r["quantity"]),
                state=r["state"],
                date=_str(r.get("date")),
            )
            for r in rows
        ]

    async def search_transfers(
        self, query: str | None = None, state: str | None = None, limit: int = 20
    ) -> list[PickingInfo]:
        domain: list[Any] = []
        if query:
            domain += ["|", "|", ("name", "ilike", query), ("origin", "ilike", query), ("partner_id.name", "ilike", query)]
        if state:
            if state not in PICKING_STATES:
                raise OdooValidationError(f"Unknown transfer state: {state}")
            domain.append(("state", "=", state))
        rows = await self._search_read(
            "stock.picking",
            domain,
            ["name", "partner_id", "state", "scheduled_date", "picking_type_id", "origin"],
            limit,
            "scheduled_date desc",
        )
        return [
            PickingInfo(
                id=r["id"],
                name=r["name"],
                partner=_name(r.get("partner_id")),
                state=r["state"],
                scheduled_date=_str(r.get("scheduled_date")),
                picking_type=_name(r.get("picking_type_id")),
                origin=_str(r.get("origin")),
            )
            for r in rows
        ]

    # --- documents -----------------------------------------------------------------------

    async def readable_attachment_ids(self, attachment_ids: list[int]) -> set[int]:
        if not attachment_ids:
            return set()
        # `search` runs with the user's rights: ir.attachment's own access rules (including the
        # access to the record the file is attached to) filter out what they may not read.
        ids = await self._call(
            "ir.attachment", "search", [[("id", "in", attachment_ids[:500])]], {"limit": 500}
        )
        return {int(i) for i in ids}

    # --- sales ---------------------------------------------------------------------------

    @staticmethod
    def _order(row: dict[str, Any], lines: list[dict[str, Any]] | None = None) -> Order:
        return Order(
            id=row["id"],
            name=row["name"],
            state=row["state"],
            partner_id=_id(row.get("partner_id")),
            partner=_name(row.get("partner_id")),
            date_order=_str(row.get("date_order")),
            amount_untaxed=float(row.get("amount_untaxed") or 0.0),
            amount_tax=float(row.get("amount_tax") or 0.0),
            amount_total=float(row.get("amount_total") or 0.0),
            currency=_name(row.get("currency_id")),
            client_order_ref=_str(row.get("client_order_ref")),
            lines=[
                OrderLine(
                    id=ln["id"],
                    product_id=_id(ln.get("product_id")),
                    description=ln["name"],
                    quantity=float(ln["product_uom_qty"]),
                    unit_price=float(ln["price_unit"]),
                    subtotal=float(ln["price_subtotal"]),
                    total=float(ln["price_total"]),
                )
                for ln in (lines or [])
            ],
        )

    async def search_orders(
        self,
        query: str | None = None,
        partner_id: int | None = None,
        state: str | None = None,
        limit: int = 20,
    ) -> list[Order]:
        domain: list[Any] = []
        if query:
            domain += ["|", ("name", "ilike", query), ("client_order_ref", "ilike", query)]
        if partner_id:
            domain.append(("partner_id", "=", partner_id))
        if state:
            if state not in ORDER_STATES:
                raise OdooValidationError(f"Unknown order state: {state}")
            domain.append(("state", "=", state))
        rows = await self._search_read("sale.order", domain, _ORDER_FIELDS, limit, "date_order desc")
        return [self._order(r) for r in rows]

    async def _order_with_lines(self, order_id: int) -> Order:
        row = await self._read_one("sale.order", order_id, _ORDER_FIELDS)
        lines = await self._call(
            "sale.order.line", "search_read", [[("order_id", "=", order_id)]], {"fields": _LINE_FIELDS, "limit": 200}
        )
        return self._order(row, lines)

    async def get_order(self, order_id: int) -> Order:
        return await self._order_with_lines(order_id)

    @staticmethod
    def _line_commands(lines: list[QuotationLineInput]) -> list[Any]:
        # Only product and quantity are sent: Odoo computes price, taxes, UoM, description.
        return [(0, 0, {"product_id": ln.product_id, "product_uom_qty": ln.quantity}) for ln in lines]

    async def create_draft_quotation(
        self, partner_id: int, lines: list[QuotationLineInput], idempotency_key: str
    ) -> Order:
        if not lines:
            raise OdooValidationError("A quotation needs at least one line")
        reference = f"AI-{idempotency_key}"[:64]
        # Idempotency: if a previous attempt already created it (e.g. the response was lost),
        # return that quotation instead of creating a duplicate.
        existing = await self._call(
            "sale.order", "search", [[("client_order_ref", "=", reference), ("partner_id", "=", partner_id)]], {"limit": 1}
        )
        if existing:
            return await self._order_with_lines(existing[0])
        order_id = await self._call(
            "sale.order",
            "create",
            [{"partner_id": partner_id, "client_order_ref": reference, "order_line": self._line_commands(lines)}],
            retry=False,  # a timed-out create may have succeeded; the reference check above covers re-runs
        )
        return await self._order_with_lines(order_id)

    async def update_draft_quotation(self, order_id: int, lines: list[QuotationLineInput]) -> Order:
        if not lines:
            raise OdooValidationError("A quotation needs at least one line")
        current = await self._read_one("sale.order", order_id, ["state"])
        if current["state"] not in EDITABLE_ORDER_STATES:
            # Courtesy pre-check for a clear message; Odoo itself enforces this on write.
            raise ConflictError("Only draft quotations can be updated")
        await self._call(
            "sale.order",
            "write",
            [[order_id], {"order_line": [(5, 0, 0), *self._line_commands(lines)]}],
            retry=False,
        )
        return await self._order_with_lines(order_id)
