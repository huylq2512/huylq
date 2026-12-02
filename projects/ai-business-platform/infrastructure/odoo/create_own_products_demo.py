"""Run setup(env) inside an Odoo shell. Creates local demo data; no secrets in source.

Returns a password only for a newly created login. Caller must store it privately.
Caller must commit and signal registry changes (or restart Odoo) after setup;
otherwise existing HTTP workers may retain cached ACL/rule information.
Uses conditional global record rules so other group grants cannot widen this restriction.
"""
import secrets

from odoo import Command
from odoo.exceptions import AccessError
from odoo.addons.ai_business_integration.services.chat_tools import execute_read_tool

PREFIX = 'ai_business_integration.'
LOGIN = 'odoo.ai.employee.test'


def setup(env):
    def save(name, model, values):
        record = env.ref(PREFIX + name, raise_if_not_found=False)
        if record:
            record.write(values)
            return record
        record = env[model].create(values)
        env['ir.model.data'].create({
            'module': 'ai_business_integration', 'name': name, 'model': model,
            'res_id': record.id, 'noupdate': True,
        })
        return record

    group = save('demo_group_own_products', 'res.groups', {
        'name': 'Test employee: own products only',
        'implied_ids': [Command.link(env.ref('base.group_user').id)],
    })
    for model in ('product.template', 'product.product'):
        suffix = model.replace('.', '_')
        model_id = env['ir.model']._get(model).id
        save('demo_own_' + suffix + '_acl', 'ir.model.access', {
            'name': 'Test employee: manage own ' + model,
            'model_id': model_id, 'group_id': group.id,
            'perm_read': True, 'perm_create': True, 'perm_write': True, 'perm_unlink': False,
        })
        save('demo_own_' + suffix + '_rule', 'ir.rule', {
            'name': 'Test employee: only products created by me (' + model + ')',
            'model_id': model_id, 'groups': [Command.clear()],
            'domain_force': "[('create_uid', '=', user.id)] if user.has_group('ai_business_integration.demo_group_own_products') else []",
            'perm_read': True, 'perm_write': True, 'perm_create': True, 'perm_unlink': True,
        })

    user = env.ref(PREFIX + 'demo_own_products_user', raise_if_not_found=False)
    password = None
    if not user:
        if env['res.users'].with_context(active_test=False).search_count([('login', '=', LOGIN)]):
            raise RuntimeError('Login already exists outside this demo; refusing to change it.')
        password = secrets.token_urlsafe(18)
        user = env['res.users'].with_context(no_reset_password=True, mail_create_nosubscribe=True).create({
            'name': 'Nhân viên Test Odoo AI', 'login': LOGIN, 'password': password,
            'company_id': env.company.id, 'company_ids': [Command.set(env.company.ids)],
            'groups_id': [Command.set((env.ref('base.group_user') | env.ref('stock.group_stock_user') | group).ids)],
            'tz': 'Asia/Ho_Chi_Minh', 'lang': 'en_US',
        })
        env['ir.model.data'].create({
            'module': 'ai_business_integration', 'name': 'demo_own_products_user',
            'model': 'res.users', 'res_id': user.id, 'noupdate': True,
        })
    else:
        user.write({'groups_id': [Command.link(group.id)]})

    sender = env['product.template'].with_user(user).with_context(allowed_company_ids=user.company_id.ids)
    assert not sender.env.su
    templates = env['product.template']
    for index in range(1, 6):
        name = 'demo_own_product_%02d' % index
        template = env.ref(PREFIX + name, raise_if_not_found=False)
        if not template:
            template = sender.create({
                'name': 'AI TEST - Sản phẩm %02d' % index,
                'default_code': 'AI-EMP-TEST-%03d' % index,
                'list_price': index * 10.0, 'type': 'consu', 'is_storable': True,
                'company_id': user.company_id.id,
            })
            env['ir.model.data'].create({
                'module': 'ai_business_integration', 'name': name, 'model': 'product.template',
                'res_id': template.id, 'noupdate': True,
            })
        assert template.create_uid == user
        assert all(variant.create_uid == user for variant in template.product_variant_ids)
        templates |= template

    visible = sender.search([])
    assert set(visible.ids) == set(templates.ids), 'Employee must see exactly five own templates.'
    totals = execute_read_tool(sender.env, 'count_products', {})
    assert totals['product_templates'] == totals['product_variants'] == 5
    foreign = env['product.template'].search([('create_uid', '!=', user.id)], limit=1)
    assert foreign
    for model, records in [('product.template', foreign), ('product.product', foreign.product_variant_ids[:1])]:
        assert records
        try:
            with env.cr.savepoint():
                records.with_user(user).read(['name'])
        except AccessError:
            pass
        else:
            raise AssertionError('Employee can read another creator\'s ' + model)
    assert env['product.template'].with_user(env.ref('base.user_admin')).search_count([]) > 5
    return {'login': LOGIN, 'password': password, 'user_id': user.id, 'name': user.name,
            'group_id': group.id, 'product_ids': templates.ids, 'counts': totals}
