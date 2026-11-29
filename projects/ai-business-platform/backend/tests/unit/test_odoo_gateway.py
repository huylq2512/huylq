from typing import Any

import pytest

from app.core.exceptions import ConflictError
from app.integrations.odoo.client import OdooCredentials
from app.integrations.odoo.errors import OdooNotFoundError, OdooUpstreamError, OdooValidationError
from app.integrations.odoo.gateway import OdooGateway
from app.integrations.schemas import QuotationLineInput

CREDS = OdooCredentials(login="alice", secret="s", uid=7)


class FakeClient:
    """Stands in for OdooClient: records calls, answers from a table (value or callable)."""

    def __init__(self, responses: dict[tuple[str, str], Any]) -> None:
        self.responses = responses
        self.calls: list[tuple[str, str, list, dict, bool]] = []

    async def call(self, creds, model, method, args=None, kwargs=None, *, retry=False, correlation_id=None):
        self.calls.append((model, method, args or [], kwargs or {}, retry))
        answer = self.responses[(model, method)]
        return answer(args, kwargs) if callable(answer) else answer


def gateway(responses) -> tuple[OdooGateway, FakeClient]:
    client = FakeClient(responses)
    return OdooGateway(client, CREDS, "corr"), client  # type: ignore[arg-type]


async def test_search_customers_uses_values_in_domain_and_clamps_limit():
    gw, client = gateway({("res.partner", "search_read"): [
        {"id": 1, "name": "ACME", "email": False, "phone": "123", "vat": "VN1", "city": False,
         "country_id": [10, "Vietnam"], "is_company": True}]})  # fmt: skip

    result = await gw.search_customers("acme'); DROP TABLE x;--", limit=9999)

    assert result[0].name == "ACME" and result[0].email is None and result[0].country == "Vietnam"
    _, _, args, kwargs, retry = client.calls[0]
    assert ("name", "ilike", "acme'); DROP TABLE x;--") in args[0]  # a plain value, never code
    assert kwargs["limit"] == 50 and retry is True


async def test_get_customer_not_found():
    gw, _ = gateway({("res.partner", "read"): []})

    with pytest.raises(OdooNotFoundError):
        await gw.get_customer(404)


async def test_stock_keeps_the_four_quantities_distinct():
    gw, _ = gateway({
        ("product.product", "read"): [{"id": 5, "name": "Laptop", "uom_id": [1, "Units"], "qty_available": 100.0,
                                       "virtual_available": 80.0, "free_qty": 70.0, "incoming_qty": 10.0, "outgoing_qty": 30.0}],
        ("stock.quant", "search_read"): [
            {"location_id": [8, "WH/Stock"], "quantity": 60.0, "reserved_quantity": 20.0},
            {"location_id": [9, "WH/Stock/Shelf"], "quantity": 40.0, "reserved_quantity": 10.0}],
    })  # fmt: skip

    stock = await gw.get_stock(5)

    assert (stock.on_hand, stock.reserved, stock.free, stock.forecasted) == (100.0, 30.0, 70.0, 80.0)
    assert (stock.incoming, stock.outgoing) == (10.0, 30.0)
    assert [loc.location for loc in stock.by_location] == ["WH/Stock", "WH/Stock/Shelf"]


async def test_price_comes_from_the_addon_when_available():
    gw, client = gateway({("ai.api", "get_product_price"): {
        "price": 90.0, "currency": "USD", "pricelist_id": 3, "pricelist_name": "VIP", "product_id": 5, "quantity": 10}})  # fmt: skip

    price = await gw.get_product_price(5, partner_id=2, quantity=10)

    assert price.unit_price == 90.0 and price.source == "pricelist" and price.pricelist_name == "VIP"
    assert client.calls[0][3] == {"product_id": 5, "partner_id": 2, "quantity": 10}


async def test_price_falls_back_to_list_price_and_says_so():
    def missing_addon(args, kwargs):
        raise OdooUpstreamError("Object ai.api doesn't exist")

    gw, _ = gateway({
        ("ai.api", "get_product_price"): missing_addon,
        ("product.product", "read"): [{"id": 5, "name": "Laptop", "list_price": 120.0}],
    })  # fmt: skip

    price = await gw.get_product_price(5)

    assert price.unit_price == 120.0 and price.source == "list_price_fallback"


async def test_price_rejects_non_positive_quantity():
    gw, client = gateway({})

    with pytest.raises(OdooValidationError):
        await gw.get_product_price(5, quantity=0)
    assert client.calls == []


async def test_low_stock_from_orderpoints_filters_by_forecast_below_minimum():
    gw, _ = gateway({("stock.warehouse.orderpoint", "search_read"): [
        {"product_id": [1, "A"], "location_id": [8, "WH/Stock"], "product_min_qty": 10.0, "product_max_qty": 50.0,
         "qty_on_hand": 4.0, "qty_forecast": 4.0, "qty_to_order": 46.0},
        {"product_id": [2, "B"], "location_id": [8, "WH/Stock"], "product_min_qty": 10.0, "product_max_qty": 50.0,
         "qty_on_hand": 30.0, "qty_forecast": 30.0, "qty_to_order": 0.0}]})  # fmt: skip

    items = await gw.low_stock()

    assert [i.product for i in items] == ["A"] and items[0].to_order == 46.0


async def test_unknown_states_are_rejected_before_calling_odoo():
    gw, client = gateway({})

    with pytest.raises(OdooValidationError):
        await gw.search_orders(state="hacked")
    with pytest.raises(OdooValidationError):
        await gw.search_transfers(state="hacked")
    assert client.calls == []


ORDER_ROW = {"id": 11, "name": "S00011", "state": "draft", "partner_id": [2, "ACME"], "date_order": "2026-11-28 10:00:00",
             "amount_untaxed": 100.0, "amount_tax": 10.0, "amount_total": 110.0, "currency_id": [1, "USD"], "client_order_ref": "AI-key1"}  # fmt: skip
LINE_ROW = {"id": 1, "product_id": [5, "Laptop"], "name": "Laptop", "product_uom_qty": 2.0, "price_unit": 50.0,
            "price_subtotal": 100.0, "price_total": 110.0}  # fmt: skip


async def test_create_quotation_sends_only_product_and_quantity():
    gw, client = gateway({
        ("sale.order", "search"): [],
        ("sale.order", "create"): 11,
        ("sale.order", "read"): [ORDER_ROW],
        ("sale.order.line", "search_read"): [LINE_ROW],
    })  # fmt: skip

    order = await gw.create_draft_quotation(2, [QuotationLineInput(product_id=5, quantity=2)], "key1")

    create = next(c for c in client.calls if c[1] == "create")
    values = create[2][0]
    assert values["partner_id"] == 2 and values["client_order_ref"] == "AI-key1"
    assert values["order_line"] == [(0, 0, {"product_id": 5, "product_uom_qty": 2})]  # no price sent
    assert "state" not in values and create[4] is False  # not retried blindly
    assert order.amount_total == 110.0 and order.lines[0].unit_price == 50.0 and order.state == "draft"
    assert not any(c[1] in {"action_confirm", "action_post"} for c in client.calls)


async def test_create_quotation_is_idempotent_when_the_reference_already_exists():
    gw, client = gateway({
        ("sale.order", "search"): [11],
        ("sale.order", "read"): [ORDER_ROW],
        ("sale.order.line", "search_read"): [LINE_ROW],
    })  # fmt: skip

    order = await gw.create_draft_quotation(2, [QuotationLineInput(product_id=5, quantity=2)], "key1")

    assert order.id == 11
    assert not any(c[1] == "create" for c in client.calls)


async def test_create_quotation_needs_lines():
    gw, _ = gateway({})

    with pytest.raises(OdooValidationError):
        await gw.create_draft_quotation(2, [], "k")


async def test_only_draft_quotations_can_be_updated():
    gw, client = gateway({("sale.order", "read"): [{"id": 11, "state": "sale"}]})

    with pytest.raises(ConflictError):
        await gw.update_draft_quotation(11, [QuotationLineInput(product_id=5, quantity=1)])
    assert not any(c[1] == "write" for c in client.calls)


async def test_update_replaces_lines_for_a_draft():
    gw, client = gateway({
        ("sale.order", "read"): lambda a, k: [{"id": 11, "state": "draft"}] if k["fields"] == ["state"] else [ORDER_ROW],
        ("sale.order", "write"): True,
        ("sale.order.line", "search_read"): [LINE_ROW],
    })  # fmt: skip

    await gw.update_draft_quotation(11, [QuotationLineInput(product_id=5, quantity=3)])

    write = next(c for c in client.calls if c[1] == "write")
    assert write[2][1]["order_line"] == [(5, 0, 0), (0, 0, {"product_id": 5, "product_uom_qty": 3})]
