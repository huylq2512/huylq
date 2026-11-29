import json
import time
import uuid
from datetime import timedelta
from unittest.mock import patch

import requests

from odoo import Command, fields
from odoo.exceptions import AccessError, MissingError, UserError
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingHttpCommon
from odoo.addons.ai_business_integration.services.ai_client import sign_request, verify_signature

SECRET = 'test-secret-do-not-use'
BASE_URL = 'http://ai.test:8000'
SEND = 'odoo.addons.ai_business_integration.services.ai_client._send'
SLEEP = 'odoo.addons.ai_business_integration.services.ai_client._sleep'
CALLBACK = '/ai_integration/api/v1/extraction_callback'


def fake_response(status=200, payload=None, raw=None):
    response = requests.Response()
    response.status_code = status
    response._content = raw if raw is not None else json.dumps(payload if payload is not None else {}).encode()
    return response


def F(value, status='extracted', confidence=0.95, note=None):
    if value is None:
        status = 'missing'
    return {'value': value, 'status': status, 'confidence': confidence, 'note': note}


def sample_result(env, **overrides):
    today = fields.Date.context_today(env['res.partner'])
    result = {
        'invoice_number': F('INV-001'), 'invoice_date': F(str(today)), 'due_date': F(str(today + timedelta(days=30))),
        'currency': F(env.company.currency_id.name), 'vendor_name': F('AI Vendor SA'),
        'vendor_tax_code': F('BE 0477.472.701'), 'customer_name': F('My Company'), 'customer_tax_code': F(None),
        'subtotal': F(200.0), 'tax_amount': F(0.0), 'total_amount': F(200.0),
        'lines': [{
            'description': F('Widget'), 'product_code': F('AI-P1'), 'quantity': F(2), 'unit_price': F(100.0),
            'tax_rate': F(None), 'line_total': F(200.0),
        }],
    }
    result.update(overrides)
    return result


class AiCommon(AccountTestInvoicingHttpCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        params = cls.env['ir.config_parameter'].sudo()
        params.set_param('ai_business_integration.api_base_url', BASE_URL)
        params.set_param('ai_business_integration.shared_secret', SECRET)
        params.set_param('ai_business_integration.callback_base_url', '')
        params.set_param('ai_business_integration.sync_models', '')
        company = cls.env.company
        ai_groups = (cls.env.ref('ai_business_integration.group_ai_user') + cls.env.ref('base.group_partner_manager')
                     + cls.env.ref('account.group_account_invoice'))
        cls.ai_user = cls.env['res.users'].with_context(no_reset_password=True).create({
            'name': 'AI Accountant', 'login': 'ai_accountant', 'email': 'ai@example.com',
            'company_id': company.id, 'company_ids': [Command.set(company.ids)],
            'groups_id': [Command.set(ai_groups.ids)],
        })
        cls.plain_user = cls.env['res.users'].with_context(no_reset_password=True).create({
            'name': 'Plain Accountant', 'login': 'plain_accountant', 'email': 'plain@example.com',
            'company_id': company.id, 'company_ids': [Command.set(company.ids)],
            'groups_id': [Command.set(cls.env.ref('account.group_account_invoice').ids)],
        })
        cls.vendor = cls.env['res.partner'].create({
            'name': 'AI Vendor SA', 'vat': 'BE0477472701', 'is_company': True})
        cls.product = cls.env['product.product'].create({
            'name': 'AI Widget', 'default_code': 'AI-P1', 'list_price': 100.0, 'standard_price': 50.0,
            'supplier_taxes_id': [Command.clear()],
        })
        cls.bill, cls.attachment = cls._make_bill()

    @classmethod
    def _make_bill(cls, with_attachment=True, **vals):
        bill = cls.env['account.move'].create({'move_type': 'in_invoice', **vals})
        attachment = cls.env['ir.attachment']
        if with_attachment:
            attachment = cls.env['ir.attachment'].create({
                'name': 'invoice.pdf', 'raw': b'%PDF-1.4 fake', 'mimetype': 'application/pdf',
                'res_model': 'account.move', 'res_id': bill.id})
        return bill, attachment

    def user_bill(self, bill=None):
        return (bill or self.bill).with_user(self.ai_user)

    def start(self, bill=None, answer=None):
        """Start an extraction as the AI user with a mocked 202 answer."""
        bill = self.user_bill(bill)
        answer = answer or fake_response(202, {'extraction_id': 'ext-%s' % uuid.uuid4(), 'status': 'pending'})
        with patch(SEND, return_value=answer) as send:
            bill.action_ai_extract()
        return bill, send

    def make_review(self, result=None, bill=None):
        bill = bill or self.bill
        bill.write({
            'ai_extraction_status': 'needs_review', 'ai_extraction_id': 'ext-review',
            'ai_extraction_result': result or sample_result(self.env), 'ai_requested_by': self.ai_user.id,
        })
        return bill

    def wizard(self, bill=None, **vals):
        bill = bill or self.bill
        wizard = self.env['ai.extraction.wizard'].with_user(self.ai_user)._create_from_move(bill.with_user(self.ai_user))
        if vals:
            wizard.write(vals)
        return wizard


@tagged('post_install', '-at_install')
class TestSigning(AiCommon):

    def test_signature_known_vector(self):
        # Vectors computed independently with a standalone HMAC script following the contract.
        self.assertEqual(
            sign_request(SECRET, '1700000000', '11111111-2222-4333-8444-555555555555', 'post',
                         '/api/v1/odoo-integration/extractions', b'{"a":1}'),
            'a2d601031964379023e3ec08bcacee9ba3310ce91b465145ba2eebd067302365')
        self.assertEqual(
            sign_request(SECRET, '1700000000', '11111111-2222-4333-8444-555555555555', 'GET',
                         '/api/v1/odoo-integration/ping', b''),
            '9f3510cf3e5610f3ed669197a414c0f394d99b52bd4647954ec8bb2b3096a1a5')

    def test_verify_signature_accepts_valid_and_rejects_tampering(self):
        now = int(time.time())
        args = (str(now), 'rid-1', 'POST', '/x/y', b'body')
        sig = sign_request(SECRET, *args)
        self.assertTrue(verify_signature(SECRET, sig, *args))
        self.assertFalse(verify_signature(SECRET, sig, str(now), 'rid-1', 'POST', '/x/y', b'other'))
        self.assertFalse(verify_signature(SECRET, sig, str(now), 'rid-1', 'POST', '/x/z', b'body'))
        self.assertFalse(verify_signature(SECRET, sig, str(now), 'rid-1', 'GET', '/x/y', b'body'))
        self.assertFalse(verify_signature('other-secret', sig, *args))
        self.assertFalse(verify_signature(SECRET, '', *args))
        self.assertFalse(verify_signature('', sig, *args))
        self.assertFalse(verify_signature(SECRET, sig, 'not-a-number', 'rid-1', 'POST', '/x/y', b'body'))

    def test_verify_signature_rejects_stale_timestamp(self):
        old = str(int(time.time()) - 301)
        sig = sign_request(SECRET, old, 'rid', 'POST', '/p', b'')
        self.assertFalse(verify_signature(SECRET, sig, old, 'rid', 'POST', '/p', b''))
        fresh = str(int(time.time()) - 299)
        sig = sign_request(SECRET, fresh, 'rid', 'POST', '/p', b'')
        self.assertTrue(verify_signature(SECRET, sig, fresh, 'rid', 'POST', '/p', b''))

    def test_outgoing_request_headers_and_signature(self):
        calls = []

        def capture(prepared, timeout):
            calls.append((dict(prepared.headers), prepared.body, prepared.url, timeout))
            return fake_response(202, {'extraction_id': 'ext-1', 'status': 'pending'})

        with patch(SEND, side_effect=capture):
            self.user_bill().action_ai_extract()
        headers, body, url, timeout = calls[0]
        self.assertEqual(url, BASE_URL + '/api/v1/odoo-integration/extractions')
        self.assertEqual(timeout, (5, 30))
        self.assertEqual(headers['X-Odoo-Db'], self.env.cr.dbname)
        self.assertEqual(headers['X-Odoo-Login'], 'ai_accountant')
        self.assertEqual(headers['X-Request-Id'], self.bill.ai_request_id)
        self.assertTrue(verify_signature(SECRET, headers['X-Signature'], headers['X-Timestamp'], headers['X-Request-Id'],
                                         'POST', '/api/v1/odoo-integration/extractions', body))
        self.assertIn(b'name="odoo_attachment_id"', body)
        self.assertIn(b'%PDF-1.4 fake', body)
        self.assertNotIn(SECRET.encode(), body)


@tagged('post_install', '-at_install')
class TestExtractionStart(AiCommon):

    def test_start_sets_pending_and_logs(self):
        bill, send = self.start()
        self.assertEqual(bill.ai_extraction_status, 'pending')
        self.assertTrue(bill.ai_extraction_id.startswith('ext-'))
        self.assertEqual(bill.ai_requested_by, self.ai_user)
        self.assertEqual(bill.ai_attachment_id, self.attachment)
        self.assertEqual(send.call_count, 1)
        log = self.env['ai.execution'].search([('request_id', '=', bill.ai_request_id)])
        self.assertEqual(len(log), 1)
        self.assertEqual((log.operation, log.status, log.http_status, log.attempts), ('extraction_start', 'success', 202, 1))
        self.assertEqual((log.res_model, log.res_id, log.user_id), ('account.move', bill.id, self.ai_user))

    def test_start_is_idempotent(self):
        bill, send = self.start()
        with patch(SEND) as send2:
            self.assertTrue(bill._ai_send_extraction())
            send2.assert_not_called()
            with self.assertRaises(UserError):
                bill.action_ai_extract()
        self.assertEqual(send.call_count, 1)

    def test_logs_contain_no_secret(self):
        self.start()
        for log in self.env['ai.execution'].search([]):
            for name in ('name', 'error', 'endpoint', 'login', 'request_id'):
                self.assertNotIn(SECRET, log[name] or '')

    def test_timeout_retries_with_same_request_id_then_stays_pending(self):
        seen = []

        def boom(prepared, timeout):
            seen.append(prepared.headers['X-Request-Id'])
            raise requests.exceptions.Timeout()

        bill = self.user_bill()
        with patch(SEND, side_effect=boom) as send, patch(SLEEP) as sleep:
            bill.action_ai_extract()
        self.assertEqual(send.call_count, 3)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1, 2])
        self.assertEqual(len(set(seen)), 1)
        self.assertEqual(seen[0], bill.ai_request_id)
        self.assertEqual(bill.ai_extraction_status, 'pending')
        self.assertFalse(bill.ai_extraction_id)
        self.assertIn('timeout', bill.ai_extraction_error)
        self.assertEqual(bill.ai_send_attempts, 1)
        log = self.env['ai.execution'].search([('request_id', '=', bill.ai_request_id)])
        self.assertEqual((log.status, log.attempts), ('error', 3))

    def test_cron_retry_reuses_request_id_and_succeeds(self):
        bill = self.user_bill()
        with patch(SEND, side_effect=requests.exceptions.ConnectionError()), patch(SLEEP):
            bill.action_ai_extract()
        request_id = bill.ai_request_id
        self.assertIn('Cannot reach', bill.ai_extraction_error)
        self.assertTrue(bill.ai_next_retry)
        bill.ai_next_retry = fields.Datetime.now() - timedelta(seconds=1)
        headers = []

        def ok(prepared, timeout):
            headers.append(prepared.headers['X-Request-Id'])
            return fake_response(202, {'extraction_id': 'ext-late', 'status': 'pending'})

        with patch(SEND, side_effect=ok):
            self.env['account.move']._cron_ai_process_extractions()
        self.assertEqual(headers, [request_id])
        self.assertEqual((bill.ai_extraction_id, bill.ai_extraction_status), ('ext-late', 'pending'))
        self.assertFalse(bill.ai_extraction_error)

    def test_server_error_retried_then_pending_with_readable_error(self):
        bill = self.user_bill()
        with patch(SEND, return_value=fake_response(500, {'error': {'message': 'boom'}})) as send, patch(SLEEP):
            bill.action_ai_extract()
        self.assertEqual(send.call_count, 3)
        self.assertEqual(bill.ai_extraction_status, 'pending')
        self.assertIn('HTTP 500', bill.ai_extraction_error)

    def test_retry_gives_up_after_max_cron_attempts(self):
        bill = self.user_bill()
        with patch(SEND, side_effect=requests.exceptions.Timeout()), patch(SLEEP):
            bill.action_ai_extract()
            for _i in range(5):
                bill.ai_next_retry = fields.Datetime.now() - timedelta(seconds=1)
                self.env['account.move']._cron_ai_process_extractions()
        self.assertEqual(bill.ai_extraction_status, 'failed')
        self.assertIn('timeout', bill.ai_extraction_error)

    def test_client_error_fails_immediately_without_retry(self):
        bill = self.user_bill()
        answer = fake_response(422, {'error': {'code': 'bad', 'message': 'Unsupported file'}})
        with patch(SEND, return_value=answer) as send, patch(SLEEP) as sleep:
            bill.action_ai_extract()
        self.assertEqual(send.call_count, 1)
        sleep.assert_not_called()
        self.assertEqual(bill.ai_extraction_status, 'failed')
        self.assertIn('Unsupported file', bill.ai_extraction_error)

    def test_auth_error_mapped_to_readable_message(self):
        bill = self.user_bill()
        with patch(SEND, return_value=fake_response(401, {'error': {'message': 'bad sig'}})) as send:
            bill.action_ai_extract()
        self.assertEqual(send.call_count, 1)
        self.assertEqual(bill.ai_extraction_status, 'failed')
        self.assertIn('signature', bill.ai_extraction_error)

    def test_invalid_response_marks_failed(self):
        bill = self.user_bill()
        with patch(SEND, return_value=fake_response(202, raw=b'<html>nope</html>')):
            bill.action_ai_extract()
        self.assertEqual(bill.ai_extraction_status, 'failed')
        self.assertIn('invalid response', bill.ai_extraction_error)
        bill2 = self.user_bill(self._make_bill()[0])
        with patch(SEND, return_value=fake_response(202, {'status': 'pending'})):
            bill2.action_ai_extract()
        self.assertEqual(bill2.ai_extraction_status, 'failed')

    def test_missing_secret_fails_clearly_without_network(self):
        self.env['ir.config_parameter'].sudo().set_param('ai_business_integration.shared_secret', '')
        bill = self.user_bill()
        with patch(SEND) as send:
            bill.action_ai_extract()
        send.assert_not_called()
        self.assertEqual(bill.ai_extraction_status, 'failed')
        self.assertIn('not configured', bill.ai_extraction_error)

    def test_requires_supported_attachment_and_draft_vendor_bill(self):
        no_att, __ = self._make_bill(with_attachment=False)
        with self.assertRaises(UserError):
            self.user_bill(no_att).action_ai_extract()
        txt, __ = self._make_bill(with_attachment=False)
        self.env['ir.attachment'].create({'name': 'a.txt', 'raw': b'x', 'mimetype': 'text/plain',
                                          'res_model': 'account.move', 'res_id': txt.id})
        with self.assertRaises(UserError):
            self.user_bill(txt).action_ai_extract()
        customer_invoice = self.env['account.move'].create({'move_type': 'out_invoice'})
        with self.assertRaises(UserError):
            customer_invoice.with_user(self.ai_user).action_ai_extract()

    def test_user_without_group_cannot_start(self):
        with patch(SEND) as send:
            with self.assertRaises(AccessError):
                self.bill.with_user(self.plain_user).action_ai_extract()
        send.assert_not_called()
        self.assertEqual(self.bill.ai_extraction_status, 'none')


@tagged('post_install', '-at_install')
class TestResultHandling(AiCommon):

    def pending_bill(self, status='pending'):
        bill, __ = self._make_bill()
        bill.write({'ai_extraction_status': status, 'ai_extraction_id': 'ext-1', 'ai_request_id': str(uuid.uuid4()),
                    'ai_requested_by': self.ai_user.id, 'ai_requested_at': fields.Datetime.now(),
                    'ai_attachment_id': self.attachment.id})
        return bill

    def test_cron_fetches_needs_review_result(self):
        bill = self.pending_bill()
        payload = {'extraction_id': 'ext-1', 'status': 'needs_review', 'result': sample_result(self.env),
                   'issues': [{'code': 'total_mismatch', 'severity': 'warning', 'message': 'check'}], 'error': None}
        with patch(SEND, return_value=fake_response(200, payload)) as send:
            self.env['account.move']._cron_ai_process_extractions()
            self.env['account.move']._cron_ai_process_extractions()  # second run: nothing left to poll
        self.assertEqual(send.call_count, 1)
        self.assertEqual(bill.ai_extraction_status, 'needs_review')
        self.assertEqual(bill.ai_extraction_result['invoice_number']['value'], 'INV-001')
        self.assertIn('total_mismatch', bill.ai_extraction_issues_display)
        self.assertTrue(bill.message_ids.filtered(lambda m: 'ready for review' in (m.body or '')))
        self.assertEqual(self.env['ai.execution'].search([('operation', '=', 'extraction_fetch')])[:1].user_id, self.ai_user)

    def test_cron_failed_processing_and_unknown(self):
        failed = self.pending_bill()
        processing = self.pending_bill()
        answers = iter([
            fake_response(200, {'extraction_id': 'x', 'status': 'failed', 'result': None, 'error': 'unreadable'}),
            fake_response(200, {'extraction_id': 'x', 'status': 'processing', 'result': None}),
        ])
        with patch(SEND, side_effect=lambda *a, **k: next(answers)):
            self.env['account.move']._cron_ai_process_extractions()
        self.assertEqual((failed.ai_extraction_status, failed.ai_extraction_error), ('failed', 'unreadable'))
        self.assertEqual(processing.ai_extraction_status, 'processing')
        unknown = self.pending_bill()
        with patch(SEND, return_value=fake_response(404, {'error': {'message': 'nope'}})):
            self.env['account.move']._cron_ai_process_extractions()
        self.assertEqual(unknown.ai_extraction_status, 'failed')

    def test_cron_transient_error_keeps_state_and_old_extractions_time_out(self):
        bill = self.pending_bill()
        with patch(SEND, side_effect=requests.exceptions.Timeout()), patch(SLEEP):
            self.env['account.move']._cron_ai_process_extractions()
        self.assertEqual(bill.ai_extraction_status, 'pending')
        bill.ai_requested_at = fields.Datetime.now() - timedelta(hours=25)
        with patch(SEND) as send:
            self.env['account.move']._cron_ai_process_extractions()
        send.assert_not_called()
        self.assertEqual(bill.ai_extraction_status, 'failed')
        self.assertIn('Timed out', bill.ai_extraction_error)

    def test_malformed_result_is_rejected(self):
        bill = self.pending_bill()
        payload = {'extraction_id': 'ext-1', 'status': 'needs_review', 'result': 'garbage'}
        with patch(SEND, return_value=fake_response(200, payload)):
            self.env['account.move']._cron_ai_process_extractions()
        self.assertEqual(bill.ai_extraction_status, 'pending')
        self.assertFalse(bill.ai_extraction_result)

    def _callback(self, payload, request_id=None, secret=SECRET, timestamp=None, path=CALLBACK):
        self.authenticate(None, None)  # binds the HTTP session to the test database
        body = json.dumps(payload).encode()
        request_id = request_id or str(uuid.uuid4())
        timestamp = timestamp or str(int(time.time()))
        headers = {
            'Content-Type': 'application/json', 'X-Request-Id': request_id, 'X-Timestamp': timestamp,
            'X-Odoo-Db': self.env.cr.dbname,
            'X-Signature': sign_request(secret, timestamp, request_id, 'POST', path, body),
        }
        return self.url_open(CALLBACK, data=body, headers=headers)

    def test_webhook_rejects_bad_and_stale_signature(self):
        bill = self.pending_bill()
        payload = {'extraction_id': 'ext-1', 'status': 'needs_review', 'request_id': 'r'}
        with patch(SEND) as send:
            self.assertEqual(self._callback(payload, secret='wrong').status_code, 401)
            self.assertEqual(self._callback(payload, timestamp=str(int(time.time()) - 1000)).status_code, 401)
            self.authenticate(None, None)
            response = self.url_open(CALLBACK, data=json.dumps(payload).encode(),
                                     headers={'Content-Type': 'application/json'})
            self.assertEqual(response.status_code, 401)
        send.assert_not_called()
        self.assertEqual(bill.ai_extraction_status, 'pending')

    def test_webhook_valid_updates_record_and_is_replay_safe(self):
        bill = self.pending_bill()
        payload = {'extraction_id': 'ext-1', 'status': 'needs_review', 'request_id': 'r'}
        answer = fake_response(200, {'extraction_id': 'ext-1', 'status': 'needs_review',
                                     'result': sample_result(self.env), 'issues': []})
        rid = str(uuid.uuid4())
        with patch(SEND, return_value=answer) as send:
            first = self._callback(payload, request_id=rid)
            self.assertEqual(first.status_code, 200, first.text)
            self.assertEqual(first.json()['extraction_status'], 'needs_review')
            replay = self._callback(payload, request_id=rid)
            self.assertEqual(replay.json()['status'], 'duplicate')
            again = self._callback(payload)  # new request id, but nothing pending any more
            self.assertEqual(again.status_code, 200)
        self.assertEqual(send.call_count, 1)
        bill.invalidate_recordset()
        self.assertEqual(bill.ai_extraction_status, 'needs_review')
        notes = bill.message_ids.filtered(lambda m: 'ready for review' in (m.body or ''))
        self.assertEqual(len(notes), 1)

    def test_webhook_unknown_extraction_and_bad_payload(self):
        self.assertEqual(self._callback({'extraction_id': 'nope', 'status': 'failed'}).status_code, 404)
        self.assertEqual(self._callback({'status': 'failed'}).status_code, 400)


@tagged('post_install', '-at_install')
class TestWizard(AiCommon):

    def test_partner_matching_helper(self):
        Partner = self.env['res.partner']
        self.assertEqual(Partner._ai_find_by_vat_or_name('be 0477.472.701', 'whatever'), (self.vendor, 'vat'))
        self.assertEqual(Partner._ai_find_by_vat_or_name(None, 'ai vendor sa'), (self.vendor, 'name'))
        self.assertEqual(Partner._ai_find_by_vat_or_name(None, 'AI Vendor'), (Partner, 'none'))
        Partner.create({'name': 'Dup Co', 'is_company': True})
        Partner.create({'name': 'Dup Co', 'is_company': True})
        self.assertEqual(Partner._ai_find_by_vat_or_name(None, 'Dup Co'), (Partner, 'ambiguous'))

    def test_confirm_creates_draft_bill_lines_and_never_posts(self):
        bill = self.make_review()
        wizard = self.wizard(bill)
        self.assertEqual(wizard.partner_id, self.vendor)
        self.assertEqual(wizard.line_ids.product_id, self.product)
        wizard.confirmed = True
        with patch.object(type(bill), 'action_post') as post:
            wizard.action_apply()
            post.assert_not_called()
        self.assertEqual(bill.state, 'draft')
        self.assertEqual(bill.partner_id, self.vendor)
        self.assertEqual(bill.ref, 'INV-001')
        self.assertEqual(len(bill.invoice_line_ids), 1)
        line = bill.invoice_line_ids
        self.assertEqual((line.product_id, line.quantity, line.price_unit, line.name), (self.product, 2.0, 100.0, 'Widget'))
        self.assertFalse(line.tax_ids)
        self.assertEqual(bill.amount_total, 200.0)
        self.assertEqual(bill.ai_extraction_status, 'applied')
        self.assertTrue(bill.message_ids.filtered(lambda m: 'applied by' in (m.body or '')))

    def test_requires_explicit_confirmation_and_cannot_apply_twice(self):
        bill = self.make_review()
        wizard = self.wizard(bill)
        with self.assertRaises(UserError):
            wizard.action_apply()
        self.assertEqual(bill.ai_extraction_status, 'needs_review')
        self.assertFalse(bill.invoice_line_ids)
        wizard.confirmed = True
        wizard.action_apply()
        with self.assertRaises(UserError):
            wizard.action_apply()

    def test_replace_vs_append_lines(self):
        bill, __ = self._make_bill(invoice_line_ids=[Command.create({'name': 'old', 'quantity': 1, 'price_unit': 5})])
        self.make_review(bill=bill)
        wizard = self.wizard(bill, confirmed=True, line_mode='append')
        wizard.action_apply()
        self.assertEqual(len(bill.invoice_line_ids), 2)
        bill2, __ = self._make_bill(invoice_line_ids=[Command.create({'name': 'old', 'quantity': 1, 'price_unit': 5})])
        self.make_review(bill=bill2)
        self.wizard(bill2, confirmed=True).action_apply()
        self.assertEqual(bill2.invoice_line_ids.mapped('name'), ['Widget'])

    def test_duplicate_detection_blocks_unless_overridden(self):
        other = self.env['account.move'].create({
            'move_type': 'in_invoice', 'partner_id': self.vendor.id, 'ref': 'INV-001',
            'invoice_date': fields.Date.today(),
            'invoice_line_ids': [Command.create({'name': 'x', 'quantity': 1, 'price_unit': 200.0, 'tax_ids': [Command.clear()]})]})
        other.button_cancel()  # any state counts
        bill = self.make_review()
        wizard = self.wizard(bill, confirmed=True)
        self.assertEqual(wizard.duplicate_move_ids, other)
        self.assertIn('duplicate', wizard.validation_errors.lower())
        with self.assertRaisesRegex(UserError, 'uplicate'):
            wizard.action_apply()
        self.assertFalse(bill.invoice_line_ids)
        wizard.allow_duplicate = True
        wizard.action_apply()
        self.assertEqual(bill.ref, 'INV-001')

    def test_different_amount_is_not_a_duplicate(self):
        self.env['account.move'].create({
            'move_type': 'in_invoice', 'partner_id': self.vendor.id, 'ref': 'INV-001',
            'invoice_line_ids': [Command.create({'name': 'x', 'quantity': 1, 'price_unit': 999.0, 'tax_ids': [Command.clear()]})]})
        wizard = self.wizard(self.make_review())
        self.assertFalse(wizard.duplicate_move_ids)

    def test_missing_and_uncertain_values_are_flagged_and_block(self):
        result = sample_result(
            self.env, invoice_number=F(None), vendor_name=F(None), vendor_tax_code=F(None),
            total_amount=F(200.0, 'uncertain', 0.4, 'blurry'),
            lines=[{'description': F('Widget'), 'product_code': F('NOPE'), 'quantity': F(2, 'uncertain', 0.3),
                    'unit_price': F(None), 'tax_rate': F(None), 'line_total': F(200.0)}])
        bill = self.make_review(result)
        wizard = self.wizard(bill, confirmed=True)
        self.assertIn('Invoice number: missing', wizard.attention_text)
        self.assertIn('Total: uncertain', wizard.attention_text)
        self.assertIn('blurry', wizard.attention_text)
        line = wizard.line_ids
        self.assertEqual(line.status, 'missing')
        self.assertEqual(line.confidence, 0.3)
        self.assertFalse(line.product_id)  # unknown code: not invented
        self.assertFalse(wizard.partner_id)
        errors = wizard.validation_errors
        self.assertIn('Invoice number is required', errors)
        self.assertIn('Vendor is required', errors)
        with self.assertRaises(UserError):
            wizard.action_apply()
        self.assertEqual(bill.ai_extraction_status, 'needs_review')
        # the human fixes the missing values explicitly
        wizard.write({'invoice_number': 'INV-9', 'partner_id': self.vendor.id})
        wizard.line_ids.unit_price = 100.0
        wizard.action_apply()
        self.assertEqual((bill.ref, bill.partner_id), ('INV-9', self.vendor))

    def test_partner_is_only_created_when_requested(self):
        result = sample_result(self.env, vendor_name=F('Brand New Vendor'), vendor_tax_code=F('XX123456789'))
        bill = self.make_review(result)
        count = self.env['res.partner'].search_count([('name', '=', 'Brand New Vendor')])
        wizard = self.wizard(bill, confirmed=True)
        self.assertFalse(wizard.partner_id)
        with self.assertRaises(UserError):
            wizard.action_apply()
        self.assertEqual(self.env['res.partner'].search_count([('name', '=', 'Brand New Vendor')]), count)
        wizard.create_partner = True
        wizard.action_apply()
        created = self.env['res.partner'].search([('name', '=', 'Brand New Vendor')])
        self.assertEqual(len(created), count + 1)
        self.assertEqual(bill.partner_id, created)

    def test_total_and_date_sanity(self):
        wizard = self.wizard(self.make_review())
        wizard.total_amount = 250.0
        self.assertIn('does not match', wizard.validation_errors)
        wizard.tax_amount = 50.0
        self.assertFalse(wizard.validation_errors)
        wizard.write({'tax_amount': 0.0, 'total_amount': 200.04})
        self.assertTrue(wizard.validation_errors)
        wizard.total_amount = 200.01
        self.assertFalse(wizard.validation_errors)
        wizard.invoice_date = fields.Date.today() + timedelta(days=60)
        self.assertIn('future', wizard.validation_errors)
        wizard.write({'invoice_date': fields.Date.today(), 'due_date': fields.Date.today() - timedelta(days=1)})
        self.assertIn('due date', wizard.validation_errors)

    def test_user_without_group_cannot_review_or_confirm(self):
        bill = self.make_review()
        with self.assertRaises(AccessError):
            bill.with_user(self.plain_user).action_ai_review()
        with self.assertRaises(AccessError):
            self.env['ai.extraction.wizard'].with_user(self.plain_user).create({'move_id': bill.id})
        wizard = self.wizard(bill, confirmed=True)
        with self.assertRaises(AccessError):
            wizard.with_user(self.plain_user).action_apply()
        self.assertEqual(bill.ai_extraction_status, 'needs_review')
        action = bill.with_user(self.ai_user).action_ai_review()
        self.assertEqual(action['res_model'], 'ai.extraction.wizard')

    def test_cannot_apply_to_posted_bill(self):
        bill = self.make_review()
        wizard = self.wizard(bill, confirmed=True)
        bill.write({'invoice_date': fields.Date.today(), 'partner_id': self.vendor.id,
                    'invoice_line_ids': [Command.create({'name': 'x', 'quantity': 1, 'price_unit': 1, 'tax_ids': [Command.clear()]})]})
        bill.action_post()
        with self.assertRaises(UserError):
            wizard.action_apply()


@tagged('post_install', '-at_install')
class TestOutbox(AiCommon):

    def new_attachment(self, res_model='res.partner', res_id=None, **vals):
        return self.env['ir.attachment'].create({
            'name': 'doc.txt', 'raw': b'hello', 'mimetype': 'text/plain', 'res_model': res_model,
            'res_id': res_id or self.vendor.id, **vals})

    def queue(self, domain=None):
        return self.env['ai.sync.queue'].search(domain or [])

    def set_sync_models(self, value='res.partner'):
        self.env['ir.config_parameter'].sudo().set_param('ai_business_integration.sync_models', value)

    def test_nothing_enqueued_by_default(self):
        with patch(SEND) as send:
            self.new_attachment()
        send.assert_not_called()
        self.assertFalse(self.queue())

    def test_only_configured_models_and_small_files_enqueue(self):
        self.set_sync_models('res.partner, account.move')
        with patch(SEND) as send:  # no HTTP inside the user's transaction
            att = self.new_attachment()
            self.new_attachment(res_model='res.users', res_id=self.env.uid)
            big = self.new_attachment(raw=b'0' * (20 * 1024 * 1024))
        send.assert_not_called()
        items = self.queue()
        self.assertEqual(items.mapped('odoo_attachment_id'), [att.id])
        self.assertEqual((items.event, items.state, items.res_model), ('upsert', 'pending', 'res.partner'))
        self.assertNotIn(big.id, items.mapped('odoo_attachment_id'))

    def test_write_merges_and_unlink_enqueues_delete(self):
        self.set_sync_models()
        att = self.new_attachment()
        att.write({'raw': b'changed'})
        self.assertEqual(len(self.queue()), 1)  # merged with the pending upsert
        att_id = att.id
        att.unlink()
        items = self.queue([('odoo_attachment_id', '=', att_id)])
        self.assertEqual(sorted(items.mapped('event')), ['delete', 'upsert'])
        self.assertEqual(items.filtered(lambda i: i.event == 'upsert').state, 'skipped')
        self.assertEqual(items.filtered(lambda i: i.event == 'delete').state, 'pending')

    def test_cron_sends_with_mock_and_marks_sent(self):
        self.set_sync_models()
        att = self.new_attachment()
        item = self.queue()
        captured = {}

        def ok(prepared, timeout):
            captured.update(headers=dict(prepared.headers), body=prepared.body, url=prepared.url)
            return fake_response(202, {'status': 'queued'})

        with patch(SEND, side_effect=ok):
            self.env['ai.sync.queue']._cron_process_queue()
        self.assertEqual((item.state, item.result, item.attempts), ('sent', 'queued', 1))
        self.assertTrue(captured['url'].endswith('/api/v1/odoo-integration/documents/sync'))
        self.assertEqual(captured['headers']['X-Request-Id'], item.request_id)
        for part in (b'name="event"', b'upsert', b'name="checksum"', att.checksum.encode(), b'hello'):
            self.assertIn(part, captured['body'])
        with patch(SEND) as send:
            self.env['ai.sync.queue']._cron_process_queue()
        send.assert_not_called()

    def test_cron_failure_backoff_same_request_id_then_sent(self):
        self.set_sync_models()
        self.new_attachment()
        item = self.queue()
        request_id = item.request_id
        with patch(SEND, side_effect=requests.exceptions.ConnectionError()), patch(SLEEP):
            self.env['ai.sync.queue']._cron_process_queue()
        self.assertEqual((item.state, item.attempts), ('pending', 1))
        self.assertGreater(item.next_try, fields.Datetime.now())
        self.assertIn('Cannot reach', item.last_error)
        with patch(SEND) as send:  # not due yet
            self.env['ai.sync.queue']._cron_process_queue()
        send.assert_not_called()
        item.next_try = fields.Datetime.now() - timedelta(seconds=1)
        with patch(SEND, return_value=fake_response(200, {'status': 'unchanged'})):
            self.env['ai.sync.queue']._cron_process_queue()
        self.assertEqual((item.state, item.result, item.request_id), ('sent', 'unchanged', request_id))

    def test_cron_client_error_fails_and_missing_attachment_is_skipped(self):
        self.set_sync_models()
        self.new_attachment()
        gone = self.new_attachment()
        self.env['ir.attachment'].with_context(ai_skip_sync=True).browse(gone.id).unlink()
        with patch(SEND, return_value=fake_response(400, {'error': {'message': 'bad'}})):
            self.env['ai.sync.queue']._cron_process_queue()
        states = sorted(self.queue().mapped('state'))
        self.assertEqual(states, ['failed', 'skipped'])
        failed = self.queue([('state', '=', 'failed')])
        failed.action_retry()
        self.assertEqual((failed.state, failed.attempts), ('pending', 0))


@tagged('post_install', '-at_install')
class TestSaleOrderAndApi(AiCommon):

    def test_ai_generated_quotation_is_logged_and_noted(self):
        order = self.env['sale.order'].create({
            'partner_id': self.vendor.id, 'ai_generated': True, 'ai_request_ref': 'chat-42',
            'order_line': [Command.create({'product_id': self.product.id, 'product_uom_qty': 1})]})
        self.assertEqual(order.state, 'draft')
        self.assertTrue(order.ai_execution_id)
        self.assertEqual(order.ai_execution_id.operation, 'quotation_created')
        self.assertTrue(order.message_ids.filtered(lambda m: 'created by the AI integration' in (m.body or '')))
        plain = self.env['sale.order'].create({'partner_id': self.vendor.id})
        self.assertFalse(plain.ai_generated or plain.ai_execution_id)

    def test_get_product_price_default_pricelist(self):
        pricelist = self.env['product.pricelist'].create({'name': 'Plain AI'})
        self.vendor.property_product_pricelist = pricelist
        res = self.env['ai.api'].with_user(self.ai_user).get_product_price(self.product.id, self.vendor.id, 3)
        self.assertEqual(res['price'], 100.0)
        self.assertEqual((res['pricelist_id'], res['product_id'], res['quantity']), (pricelist.id, self.product.id, 3.0))
        self.assertEqual(res['currency'], pricelist.currency_id.name)
        res = self.env['ai.api'].with_user(self.ai_user).get_product_price(self.product.id)
        self.assertTrue(res['pricelist_id'])
        self.assertIsInstance(res['price'], float)

    def test_get_product_price_quantity_breakpoint_discount(self):
        pricelist = self.env['product.pricelist'].create({
            'name': 'Volume AI',
            'item_ids': [Command.create({'applied_on': '3_global', 'compute_price': 'percentage',
                                         'percent_price': 10.0, 'min_quantity': 10})]})
        api = self.env['ai.api'].with_user(self.ai_user)
        self.assertEqual(api.get_product_price(self.product.id, False, 1, pricelist.id)['price'], 100.0)
        res = api.get_product_price(self.product.id, False, 10, pricelist.id)
        self.assertEqual(res['price'], 90.0)
        self.assertEqual(res['pricelist_name'], 'Volume AI')

    def test_get_product_price_without_any_pricelist_uses_list_price(self):
        self.env['product.pricelist'].search([]).active = False
        res = self.env['ai.api'].with_user(self.ai_user).get_product_price(self.product.id)
        self.assertEqual((res['price'], res['pricelist_id']), (100.0, False))

    def test_get_product_price_bad_input(self):
        api = self.env['ai.api'].with_user(self.ai_user)
        with self.assertRaises(MissingError):
            api.get_product_price(99999999)
        with self.assertRaises(MissingError):
            api.get_product_price(self.product.id, 99999999)
        with self.assertRaises(MissingError):
            api.get_product_price(self.product.id, False, 1, 99999999)
        with self.assertRaises(UserError):
            api.get_product_price(self.product.id, False, 0)
