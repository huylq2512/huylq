"""Read-only Discuss tools. Never sudo: this environment belongs to the chat sender."""

import hashlib

from odoo import _
from odoo.exceptions import AccessError, UserError

READ_TOOLS = {
    'search_products', 'get_product_price', 'check_stock', 'search_customers',
    'get_customer', 'search_orders', 'get_order', 'count_products',
}


def allowed_read_tools(env):
    tools = set(READ_TOOLS)
    if not env.user.has_group('sales_team.group_sale_salesman'):
        tools -= {'search_orders', 'get_order'}
    if not env.user.has_group('stock.group_stock_user'):
        tools.discard('check_stock')
    return tools


def chat_context_key(env):
    # Reset old policy/history and segregate answers when effective group membership changes.
    groups = ','.join(map(str, sorted(env.user.groups_id.ids)))
    fingerprint = hashlib.sha256(groups.encode()).hexdigest()[:20]
    companies = ','.join(map(str, sorted(env.companies.ids)))
    return 'sales-policy-v2:%s:%s:%s' % (env.company.id, companies, fingerprint)


def _positive_id(value):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise UserError(_("Invalid record ID."))
    return value


def _limit(params):
    value = params.get('limit', 10)
    if isinstance(value, bool) or not isinstance(value, int):
        raise UserError(_("Invalid result limit."))
    return max(1, min(value, 20))


def _query(params):
    value = params.get('query') or ''
    if not isinstance(value, str) or len(value) > 200:
        raise UserError(_("Invalid search text."))
    return value.strip()


def _customer(partner):
    partner.check_access('read')
    return {'id': partner.id, 'name': partner.name, 'email': partner.email or None,
            'phone': partner.phone or None, 'vat': partner.vat or None}


def _order(order, lines=False):
    order.check_access('read')
    result = {'id': order.id, 'name': order.name, 'state': order.state,
              'partner_id': order.partner_id.id, 'partner_name': order.partner_id.name,
              'amount_total': order.amount_total, 'currency': order.currency_id.name}
    if lines:
        result['lines'] = [{'product_id': line.product_id.id, 'description': line.name,
                            'quantity': line.product_uom_qty, 'unit_price': line.price_unit,
                            'subtotal': line.price_subtotal}
                           for line in order.order_line if not line.display_type]
    return result


def execute_read_tool(env, name, params):
    if name not in READ_TOOLS or not isinstance(params, dict):
        raise UserError(_("This chat only supports approved read-only tools."))
    if env.su:
        raise AccessError(_("AI lookups must run with the sender's own access rights."))
    if name not in allowed_read_tools(env):
        if name in ('search_orders', 'get_order'):
            raise AccessError(_("You need a Sales user role to query sales orders through Odoo AI."))
        raise AccessError(_("You do not have permission to use this AI lookup."))
    if name == 'count_products':
        query = _query(params)
        domain = ['|', ('name', 'ilike', query), ('default_code', 'ilike', query)] if query else []
        return {
            'product_templates': env['product.template'].with_context(active_test=True).search_count(domain),
            'product_variants': env['product.product'].with_context(active_test=True).search_count(domain),
            'query': query, 'active_only': True,
            'scope': 'Catalog records visible to this user and allowed companies; not stock quantities.',
        }
    if name == 'search_products':
        query = _query(params)
        products = env['product.product'].search(
            ['|', ('name', 'ilike', query), ('default_code', 'ilike', query)], limit=_limit(params))
        return [{'id': p.id, 'name': p.display_name, 'default_code': p.default_code or None,
                 'list_price': p.lst_price, 'currency': p.currency_id.name,
                 'uom': p.uom_id.name, 'is_storable': p.is_storable} for p in products]
    if name == 'check_stock':
        if not env.user.has_group('stock.group_stock_user'):
            raise AccessError(_("You do not have permission to view inventory."))
        product = env['product.product'].browse(_positive_id(params.get('product_id'))).exists()
        if not product:
            raise UserError(_("Product not found."))
        product.check_access('read')
        return {'product_id': product.id, 'name': product.display_name,
                'on_hand': product.qty_available, 'free': product.free_qty,
                'reserved': product.qty_available - product.free_qty,
                'forecasted': product.virtual_available, 'uom': product.uom_id.name}
    if name == 'get_product_price':
        quantity = params.get('quantity', 1)
        if isinstance(quantity, bool) or not isinstance(quantity, (int, float)) or not 0 < quantity <= 1_000_000:
            raise UserError(_("Invalid quantity."))
        partner_id = params.get('partner_id')
        return env['ai.api'].get_product_price(
            _positive_id(params.get('product_id')),
            partner_id=_positive_id(partner_id) if partner_id else False, quantity=quantity)
    if name == 'search_customers':
        query = _query(params)
        partners = env['res.partner'].search(
            ['|', '|', ('name', 'ilike', query), ('email', 'ilike', query), ('vat', 'ilike', query)],
            limit=_limit(params))
        return [_customer(p) for p in partners]
    if name == 'get_customer':
        partner = env['res.partner'].browse(_positive_id(params.get('customer_id'))).exists()
        if not partner:
            raise UserError(_("Customer not found."))
        return _customer(partner)
    if name == 'search_orders':
        domain = []
        query = _query(params)
        if query:
            domain += ['|', ('name', 'ilike', query), ('client_order_ref', 'ilike', query)]
        if params.get('partner_id'):
            domain.append(('partner_id', '=', _positive_id(params['partner_id'])))
        state = params.get('state')
        if state:
            if state not in ('draft', 'sent', 'sale', 'cancel'):
                raise UserError(_("Invalid order state."))
            domain.append(('state', '=', state))
        return [_order(order) for order in env['sale.order'].search(domain, limit=_limit(params), order='id desc')]
    order = env['sale.order'].browse(_positive_id(params.get('order_id'))).exists()
    if not order:
        raise UserError(_("Order not found."))
    return _order(order, lines=True)
