import json
from unittest.mock import patch

from odoo import Command
from odoo.exceptions import AccessError, UserError
from odoo.tests import TransactionCase, tagged

from odoo.addons.ai_business_integration.services.chat_tools import execute_read_tool
from odoo.addons.ai_business_integration.services.ai_client import AiClient, AiTimeoutError

CLIENT_TURN = 'odoo.addons.ai_business_integration.services.ai_client.AiClient.chat_turn'


@tagged('post_install', '-at_install')
class TestOdooAiChat(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        groups = cls.env.ref('base.group_user') | cls.env.ref('stock.group_stock_user')
        cls.sender, cls.other = cls.env['res.users'].with_context(no_reset_password=True).create([
            {'name': name, 'login': login, 'groups_id': [Command.set(groups.ids)]}
            for name, login in [('AI Chat Sender', 'ai_chat_sender'), ('AI Chat Other', 'ai_chat_other')]
        ])
        cls.product = cls.env['product.product'].create({'name': 'AI Chat Test Chair', 'list_price': 25})

    def _chat(self, user=None):
        return self.env['discuss.channel'].with_user(user or self.sender)._ai_get_or_create_chat()

    def _post(self, text='Có sản phẩm ghế không?'):
        channel = self._chat()
        message = channel.message_post(body=text, message_type='comment', subtype_xmlid='mail.mt_comment')
        job = self.env['ai.chat.request'].search([('request_message_id', '=', message.id)])
        return channel, message, job

    def test_private_ai_identity_is_separate_from_odoobot(self):
        channel = self._chat()
        self.assertEqual(channel, self._chat())
        self.assertNotEqual(channel, self._chat(self.other))
        self.assertEqual(set(channel.sudo().channel_partner_ids.ids), {
            self.sender.partner_id.id, self.env.ref('ai_business_integration.partner_odoo_ai').id})
        self.assertNotIn(self.env.ref('base.partner_root'), channel.sudo().channel_partner_ids)
        with self.assertRaises(AccessError):
            channel.with_user(self.other).check_access('read')

    def test_post_only_enqueues_and_does_not_call_model_in_user_transaction(self):
        with patch(CLIENT_TURN) as turn:
            _, _, job = self._post()
        turn.assert_not_called()
        self.assertEqual(job.state, 'pending')
        self.assertEqual(job.user_id, self.sender)
        self.assertFalse(self.env['ai.chat.request'].search([('user_id', '=', self.other.id)]))

    def test_chat_timeout_does_not_retry_and_publishes_readable_failure(self):
        import requests

        _, _, job = self._post()
        self.env['ir.config_parameter'].sudo().set_param('ai_business_integration.api_base_url', 'http://ai.test')
        self.env['ir.config_parameter'].sudo().set_param('ai_business_integration.shared_secret', 'test-secret')
        with patch('odoo.addons.ai_business_integration.services.ai_client._send',
                   side_effect=requests.exceptions.Timeout) as send:
            with self.assertRaises(AiTimeoutError):
                AiClient(job._sender_env()).chat_turn([{'role': 'user', 'content': 'Có ghế không?'}])
        send.assert_called_once()
        with patch(CLIENT_TURN, side_effect=AiTimeoutError('timeout')):
            job._process_one()
        self.assertEqual(job.state, 'failed')
        self.assertIn('phản hồi chậm', job.response_message_id.body)

    def test_worker_uses_sender_rights_and_publishes_native_reply_once(self):
        channel, _, job = self._post()
        replies = [
            {'reply': '', 'tool_calls': [{'call_id': 'p1', 'name': 'search_products',
                                         'arguments': '{"query":"AI Chat Test Chair","limit":5}'}]},
            {'reply': 'Có AI Chat Test Chair, giá niêm yết 25.', 'tool_calls': []},
        ]
        with patch(CLIENT_TURN, side_effect=replies) as turn:
            job._process_one()
            job._process_one()
        self.assertEqual(turn.call_count, 2)
        result_item = turn.call_args.args[0][-1]
        self.assertEqual(json.loads(result_item['output'])[0]['id'], self.product.id)
        self.assertEqual(job.state, 'done')
        self.assertEqual(job.response_message_id.author_id, self.env.ref('ai_business_integration.partner_odoo_ai'))
        self.assertEqual(job.response_message_id.res_id, channel.id)
        self.assertEqual(job._sender_env().uid, self.sender.id)
        self.assertFalse(job._sender_env().su)

    def test_user_without_inventory_group_cannot_read_stock(self):
        self.sender.write({'groups_id': [Command.set(self.env.ref('base.group_user').ids)]})
        with self.assertRaises(AccessError):
            execute_read_tool(self.env['product.product'].with_user(self.sender).env,
                              'check_stock', {'product_id': self.product.id})

    def test_record_rules_apply_to_product_search(self):
        self.env['ir.rule'].create({
            'name': 'Hide AI Chat test product', 'model_id': self.env['ir.model']._get('product.product').id,
            'domain_force': "[('id', '!=', %s)]" % self.product.id,
        })
        result = execute_read_tool(self.env['product.product'].with_user(self.sender).env,
                                   'search_products', {'query': 'AI Chat Test Chair'})
        self.assertEqual(result, [])

    def test_write_tools_are_never_executable_in_chat(self):
        with self.assertRaises(UserError):
            execute_read_tool(self.env['product.product'].with_user(self.sender).env,
                              'create_draft_quotation', {})

    def test_model_html_is_escaped_and_cannot_requeue_itself(self):
        _, _, job = self._post()
        with patch(CLIENT_TURN, return_value={'reply': '<script>alert(1)</script>', 'tool_calls': []}):
            job._process_one()
        self.assertIn('&lt;script&gt;', job.response_message_id.body)
        self.assertEqual(self.env['ai.chat.request'].search_count([('channel_id', '=', job.channel_id.id)]), 1)

    def test_deactivated_user_is_not_queried(self):
        _, _, job = self._post()
        self.sender.active = False
        with patch(CLIENT_TURN) as turn:
            job._process_one()
        turn.assert_not_called()
        self.assertEqual(job.state, 'failed')

    def test_active_company_order_and_company_revocation_are_preserved(self):
        company = self.env['res.company'].create({'name': 'AI Chat Second Company'})
        self.sender.write({'company_ids': [Command.link(company.id)]})
        channel = self._chat().with_context(allowed_company_ids=[company.id, self.env.company.id])
        message = channel.message_post(body='Sản phẩm nào?', message_type='comment', subtype_xmlid='mail.mt_comment')
        job = self.env['ai.chat.request'].search([('request_message_id', '=', message.id)])
        self.assertEqual(job._sender_env().company, company)
        self.sender.write({'company_ids': [Command.unlink(company.id)]})
        with self.assertRaises(AccessError):
            job._sender_env()

    def test_count_products_is_not_capped_and_excludes_archived_records(self):
        templates = self.env['product.template'].create([
            {'name': 'Count Catalog Probe %02d' % index} for index in range(25)
        ])
        self.env['product.template'].create({'name': 'Count Catalog Probe Archived', 'active': False})
        sender_env = self.env['product.product'].with_user(self.sender).env
        result = execute_read_tool(sender_env, 'count_products', {'query': 'Count Catalog Probe'})
        self.assertEqual(result['product_templates'], 25)
        self.assertEqual(result['product_variants'], 25)
        self.assertTrue(result['active_only'])
        # Exact totals over the full accessible catalog, not the 20-row search limit.
        total = execute_read_tool(sender_env, 'count_products', {})
        self.assertEqual(total['product_templates'], sender_env['product.template'].search_count([]))
        self.assertEqual(total['product_variants'], sender_env['product.product'].search_count([]))
        self.assertGreaterEqual(total['product_templates'], len(templates))

    def test_count_products_respects_sender_record_rules(self):
        template = self.env['product.template'].create({'name': 'Hidden Catalog Counter Probe'})
        self.env['ir.rule'].create({
            'name': 'Hide counted template', 'model_id': self.env['ir.model']._get('product.template').id,
            'domain_force': "[('id', '!=', %s)]" % template.id,
        })
        self.env['ir.rule'].create({
            'name': 'Hide counted variant', 'model_id': self.env['ir.model']._get('product.product').id,
            'domain_force': "[('product_tmpl_id', '!=', %s)]" % template.id,
        })
        result = execute_read_tool(self.env['product.product'].with_user(self.sender).env,
                                   'count_products', {'query': 'Hidden Catalog Counter Probe'})
        self.assertEqual(result['product_templates'], 0)
        self.assertEqual(result['product_variants'], 0)
        # The newly supported operation must also be recordable in the audit log.
        log = self.env['ai.execution']._create_log({'operation': 'discuss_chat', 'status': 'success'})
        self.assertEqual(log.operation, 'discuss_chat')

    def test_inventory_user_cannot_query_sales_even_if_odoo_acl_allows_read(self):
        from odoo.addons.ai_business_integration.services.chat_tools import allowed_read_tools

        sender_env = self.env['sale.order'].with_user(self.sender).env
        self.assertFalse(self.sender.has_group('sales_team.group_sale_salesman'))
        self.assertTrue(sender_env['sale.order'].check_access_rights('read', raise_exception=False))
        self.assertNotIn('search_orders', allowed_read_tools(sender_env))
        self.assertNotIn('get_order', allowed_read_tools(sender_env))
        for name, params in [('search_orders', {}), ('get_order', {'order_id': 1})]:
            with self.assertRaises(AccessError):
                execute_read_tool(sender_env, name, params)

    def test_sales_role_still_uses_sales_record_rules(self):
        self.sender.write({'groups_id': [Command.link(self.env.ref('sales_team.group_sale_salesman').id)]})
        own = self.env['sale.order'].create({'partner_id': self.sender.partner_id.id, 'user_id': self.sender.id})
        other = self.env['sale.order'].create({'partner_id': self.other.partner_id.id, 'user_id': self.other.id})
        sender_env = self.env['sale.order'].with_user(self.sender).env
        own_result = execute_read_tool(sender_env, 'get_order', {'order_id': own.id})
        self.assertEqual(own_result['id'], own.id)
        self.assertEqual(execute_read_tool(sender_env, 'search_orders', {'query': other.name}), [])
        with self.assertRaises(AccessError):
            execute_read_tool(sender_env, 'get_order', {'order_id': other.id})

    def test_history_is_reset_for_legacy_policy_and_group_changes(self):
        _, _, previous = self._post('Đơn bán của tôi?')
        previous.write({'state': 'done', 'answer': 'OLD CONFIDENTIAL SALES AMOUNT'})
        _, _, current = self._post('Tôi đã hỏi gì?')
        sender_env = current._sender_env()
        self.assertIn('OLD CONFIDENTIAL SALES AMOUNT', str(current._history(sender_env)))
        previous.company_key = 'legacy-key'
        self.assertNotIn('OLD CONFIDENTIAL SALES AMOUNT', str(current._history(sender_env)))
        previous.company_key = current.company_key
        self.sender.write({'groups_id': [Command.link(self.env.ref('sales_team.group_sale_salesman').id)]})
        self.assertNotIn('OLD CONFIDENTIAL SALES AMOUNT', str(current._history(current._sender_env())))
