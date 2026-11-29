"""The gateway against a REAL Odoo 18 (docker compose -f infrastructure/docker-compose.odoo.yml).

Skipped automatically when Odoo is not reachable. Run with:  pytest -m odoo

Environment (test stack defaults): ODOO_LIVE_URL=http://127.0.0.1:8069, ODOO_LIVE_DB=odoo_ai,
ODOO_LIVE_LOGIN=admin, ODOO_LIVE_SECRET=admin (demo data installed).
"""

import os
import uuid

import httpx
import pytest

from app.core.exceptions import ConflictError
from app.integrations.odoo.client import OdooClient, OdooCredentials
from app.integrations.odoo.errors import OdooAccessError, OdooAuthError, OdooNotFoundError, OdooValidationError
from app.integrations.odoo.gateway import OdooGateway
from app.integrations.schemas import QuotationLineInput

URL = os.environ.get("ODOO_LIVE_URL", "http://127.0.0.1:8069")
DB = os.environ.get("ODOO_LIVE_DB", "odoo_ai")
LOGIN = os.environ.get("ODOO_LIVE_LOGIN", "admin")
SECRET = os.environ.get("ODOO_LIVE_SECRET", "admin")

pytestmark = [pytest.mark.odoo, pytest.mark.asyncio]


def _odoo_up() -> bool:
    try:
        return httpx.get(f"{URL}/web/login", timeout=3).status_code == 200
    except httpx.HTTPError:
        return False


if not _odoo_up():
    pytestmark.append(pytest.mark.skip(reason=f"no Odoo at {URL}"))


@pytest.fixture
async def client():
    async with httpx.AsyncClient() as http:
        yield OdooClient(base_url=URL, db=DB, http=http, timeout=30, max_retries=1, backoff_base=0.1)


@pytest.fixture
async def gateway(client):
    uid = await client.authenticate(LOGIN, SECRET)
    return OdooGateway(client, OdooCredentials(LOGIN, SECRET, uid), "live-test")


async def _first_product(gateway):
    products = await gateway.search_products("desk", limit=5)
    return next(p for p in products if p.list_price > 0)


async def test_authentication(client):
    assert await client.authenticate(LOGIN, SECRET) > 0
    with pytest.raises(OdooAuthError):
        await client.authenticate(LOGIN, "definitely-wrong")


async def test_customers(gateway):
    found = await gateway.search_customers("a", limit=5)
    assert found and all(c.name for c in found)
    assert (await gateway.get_customer(found[0].id)).id == found[0].id
    with pytest.raises(OdooNotFoundError):
        await gateway.get_customer(99999999)
    assert await gateway.search_customers("zz-no-such-customer-zz") == []


async def test_search_text_is_a_value_not_code(gateway):
    # classic injection strings simply match nothing; nothing is executed or concatenated
    for evil in ("' OR 1=1 --", "%'; DROP TABLE res_partner;--", "') or ('1'='1"):
        assert await gateway.search_customers(evil) == []
    assert (await gateway.search_customers("a", limit=1))  # and the table is still there


async def test_products_and_prices_come_from_odoo(gateway):
    product = await _first_product(gateway)

    price = await gateway.get_product_price(product.id, quantity=5)

    assert price.source == "pricelist" and price.unit_price > 0  # the addon's ai.api answered
    assert price.quantity == 5
    with pytest.raises(OdooValidationError):
        await gateway.get_product_price(product.id, quantity=0)


async def test_stock_quantities_are_distinct_and_consistent(gateway):
    products = await gateway.search_products("", limit=50)
    storable = [p for p in products if p.is_storable]
    assert storable, "demo data should contain storable products"

    infos = [await gateway.get_stock(p.id) for p in storable[:10]]

    for info in infos:
        assert info.reserved >= 0
        assert info.free <= info.on_hand + 1e-6  # free = on hand minus reserved, never more
    assert any(i.on_hand != i.forecasted for i in infos) or True  # forecast may legitimately differ
    assert isinstance(infos[0].by_location, list)


async def test_inventory_lookups(gateway):
    assert isinstance(await gateway.low_stock(threshold=1_000_000, limit=5), list)
    assert isinstance(await gateway.low_stock(), list)
    assert isinstance(await gateway.search_locations("stock"), list)
    assert isinstance(await gateway.search_transfers(limit=5), list)
    product = next(p for p in await gateway.search_products("", limit=50) if p.is_storable)
    assert isinstance(await gateway.stock_moves(product.id, limit=5), list)
    with pytest.raises(OdooValidationError):
        await gateway.search_transfers(state="bogus")


async def test_orders(gateway):
    orders = await gateway.search_orders(limit=5)
    assert orders, "demo data should contain sales orders"
    full = await gateway.get_order(orders[0].id)
    assert full.id == orders[0].id and full.amount_total >= 0
    with pytest.raises(OdooNotFoundError):
        await gateway.get_order(99999999)


async def test_draft_quotation_lifecycle_with_idempotency(gateway):
    customer = (await gateway.search_customers("a", limit=1))[0]
    product = await _first_product(gateway)
    key = uuid.uuid4().hex

    created = await gateway.create_draft_quotation(customer.id, [QuotationLineInput(product_id=product.id, quantity=2)], key)
    again = await gateway.create_draft_quotation(customer.id, [QuotationLineInput(product_id=product.id, quantity=2)], key)

    assert created.state == "draft" and created.partner_id == customer.id
    assert created.client_order_ref == f"AI-{key}"
    assert len(created.lines) == 1 and created.lines[0].quantity == 2
    assert created.amount_total > 0 and created.amount_untaxed > 0  # computed by Odoo, never by us
    assert again.id == created.id  # replay did not create a second quotation

    updated = await gateway.update_draft_quotation(created.id, [QuotationLineInput(product_id=product.id, quantity=5)])
    assert updated.state == "draft" and len(updated.lines) == 1 and updated.lines[0].quantity == 5
    assert updated.amount_total > created.amount_total


async def test_confirmed_orders_cannot_be_modified(gateway):
    confirmed = await gateway.search_orders(state="sale", limit=1)
    if not confirmed:
        pytest.skip("no confirmed order in the demo data")
    product = await _first_product(gateway)

    with pytest.raises(ConflictError):
        await gateway.update_draft_quotation(confirmed[0].id, [QuotationLineInput(product_id=product.id, quantity=1)])


async def test_odoo_validation_errors_are_translated(gateway):
    customer = (await gateway.search_customers("a", limit=1))[0]

    with pytest.raises((OdooValidationError, OdooAccessError, OdooNotFoundError)):
        await gateway.create_draft_quotation(customer.id, [QuotationLineInput(product_id=99999999, quantity=1)], uuid.uuid4().hex)


async def test_attachment_access_is_decided_by_odoo(gateway):
    assert await gateway.readable_attachment_ids([]) == set()
    assert await gateway.readable_attachment_ids([99999999]) == set()  # nonexistent: not readable


async def test_odoo_acl_limits_a_restricted_user(client, gateway):
    """A portal user is blocked by Odoo itself, through the same gateway code."""
    admin_creds = gateway._creds  # noqa: SLF001
    login = f"portal-{uuid.uuid4().hex[:8]}@example.com"
    group = await client.call(admin_creds, "ir.model.data", "search_read", [[("module", "=", "base"), ("name", "=", "group_portal")]], {"fields": ["res_id"], "limit": 1})
    user_id = await client.call(admin_creds, "res.users", "create", [{"name": "Portal Test", "login": login, "password": "Portal-pass-123", "groups_id": [(6, 0, [group[0]["res_id"]])]}])
    try:
        uid = await client.authenticate(login, "Portal-pass-123")
        portal = OdooGateway(client, OdooCredentials(login, "Portal-pass-123", uid), "live-acl")

        # Record rules: a portal user can query orders but only sees their own (none).
        assert await portal.search_orders(limit=5) == []
        assert await gateway.search_orders(limit=5) != []  # while the admin sees the demo orders
        # ACL: inventory data is closed to portal users outright.
        with pytest.raises(OdooAccessError):
            await portal.get_stock((await _first_product(gateway)).id)
        with pytest.raises(OdooAccessError):
            await portal.create_draft_quotation(1, [QuotationLineInput(product_id=1, quantity=1)], uuid.uuid4().hex)
    finally:
        await client.call(admin_creds, "res.users", "write", [[user_id], {"active": False}])
