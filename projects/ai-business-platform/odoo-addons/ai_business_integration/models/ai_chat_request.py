"""Durable asynchronous Discuss work; the cron worker executes tools as the sender."""

import json
import logging

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, MissingError, UserError

from ..services.ai_client import AiClient, AiClientError, AiResponseError, AiServerError, AiTimeoutError
from ..services.chat_tools import execute_read_tool, allowed_read_tools, chat_context_key

_logger = logging.getLogger(__name__)
MAX_STEPS = 6


class AiChatRequest(models.Model):
    _name = 'ai.chat.request'
    _description = 'Odoo AI private chat request'
    _order = 'id'

    channel_id = fields.Many2one('discuss.channel', required=True, ondelete='cascade', index=True)
    user_id = fields.Many2one('res.users', required=True, ondelete='cascade', index=True)
    request_message_id = fields.Many2one('mail.message', required=True, ondelete='cascade', index=True)
    response_message_id = fields.Many2one('mail.message', ondelete='set null')
    question = fields.Text(required=True)
    answer = fields.Text()
    company_ids = fields.Many2many('res.company', string='Companies allowed by the sender')
    company_id = fields.Many2one('res.company', required=True, string='Active company')
    company_key = fields.Char(required=True)
    state = fields.Selection([('pending', 'Pending'), ('done', 'Done'), ('failed', 'Failed')],
                             default='pending', required=True, index=True)
    error = fields.Text()

    _sql_constraints = [('request_message_unique', 'unique(request_message_id)', 'This message is already queued.')]

    def _sender_env(self):
        self.ensure_one()
        user = self.user_id
        bot = self.env.ref('ai_business_integration.partner_odoo_ai')
        if (not user.active or not user._is_internal()
                or self.channel_id.ai_chat_owner_id != user
                or set(self.channel_id.channel_partner_ids.ids) != {bot.id, user.partner_id.id}
                or self.request_message_id.author_id != user.partner_id
                or self.request_message_id.model != 'discuss.channel'
                or self.request_message_id.res_id != self.channel_id.id
                or not self.company_ids or not self.company_ids <= user.company_ids
                or self.company_id not in self.company_ids):
            raise AccessError(_("Your access to this Odoo AI conversation has changed."))
        # with_user drops sudo, including when the worker runs as the system user.
        company_ids = [self.company_id.id, *(self.company_ids - self.company_id).ids]
        return self.with_user(user).with_context(
            allowed_company_ids=company_ids, lang=user.lang or 'en_US').env

    def _history(self, sender_env):
        if self.company_key != chat_context_key(sender_env):
            return [{'role': 'user', 'content': self.question}]
        previous = self.search([
            ('channel_id', '=', self.channel_id.id), ('user_id', '=', self.user_id.id),
            ('company_key', '=', self.company_key), ('state', '=', 'done'), ('id', '<', self.id),
        ], order='id desc', limit=4)
        items = []
        for job in reversed(previous):
            items.extend([{'role': 'user', 'content': job.question[:4000]},
                          {'role': 'assistant', 'content': (job.answer or '')[:4000]}])
        items.append({'role': 'user', 'content': self.question})
        return items

    def _answer(self, sender_env):
        items = self._history(sender_env)
        client = AiClient(sender_env, login=self.user_id.login)
        for step in range(MAX_STEPS):
            turn = client.chat_turn(items, request_id='chat-%s-%s' % (self.id, step),
                                    allowed_tools=sorted(allowed_read_tools(sender_env)))
            calls = turn.get('tool_calls')
            if not calls:
                answer = turn.get('reply', '').strip()
                if not answer:
                    raise AiResponseError(_("The AI service returned an empty reply."))
                return answer
            # Preserve provider metadata and the entire parallel call batch before any output.
            for call in calls:
                items.append({
                    'type': 'function_call', 'call_id': call['call_id'], 'name': call['name'],
                    'arguments': call['arguments'], **call.get('extra', {}),
                })
            for call in calls:
                try:
                    data = execute_read_tool(sender_env, call['name'], json.loads(call['arguments']))
                except (AccessError, MissingError):
                    data = {'error': 'Bạn không có quyền đọc dữ liệu này hoặc bản ghi không tồn tại.'}
                except UserError as exc:
                    data = {'error': str(exc.args[0])}
                output = json.dumps(data, ensure_ascii=False, default=str)
                if len(output) > 8000:
                    output = output[:7900] + '\n[Kết quả đã rút gọn; hãy thu hẹp câu hỏi.]'
                items.append({'type': 'function_call_output', 'call_id': call['call_id'], 'output': output})
        return _("Tôi chưa hoàn thành tra cứu trong số bước cho phép. Hãy hỏi cụ thể hơn về một sản phẩm hoặc đơn hàng.")

    def _process_one(self):
        self.ensure_one()
        self.env.cr.execute('SELECT id FROM ai_chat_request WHERE id = %s FOR UPDATE SKIP LOCKED', (self.id,))
        if not self.env.cr.fetchone():
            return
        self.invalidate_recordset(['state'])
        if self.state != 'pending':
            return
        if self.search_count([('channel_id', '=', self.channel_id.id), ('state', '=', 'pending'), ('id', '<', self.id)]):
            return  # Preserve the order of consecutive questions, including under concurrent workers.
        try:
            sender_env = self._sender_env()
            answer = self._answer(sender_env)
            state, error = 'done', False
        except AccessError:
            answer = _("Quyền truy cập của bạn đã thay đổi. Tôi không thể tiếp tục tra cứu dữ liệu này.")
            state, error = 'failed', 'sender access changed'
        except AiClientError as exc:
            error = str(exc.args[0])[:500]
            if isinstance(exc, (AiServerError, AiTimeoutError)):
                answer = _("Dịch vụ AI đang quá tải hoặc phản hồi chậm. Bạn hãy gửi lại câu hỏi sau ít phút.")
            else:
                answer = _("Chưa thể trả lời từ dịch vụ AI. %s Hãy thử lại sau.", error)
            state = 'failed'
        except Exception:
            _logger.exception('Odoo AI chat request %s failed', self.id)
            answer = _("Có lỗi khi xử lý câu hỏi. Hãy thử lại hoặc liên hệ quản trị viên.")
            state, error = 'failed', 'internal error'
        response = self.channel_id._ai_post_reply(answer)
        self.write({'state': state, 'error': error, 'answer': answer, 'response_message_id': response.id})

    @api.model
    def _cron_process_requests(self, limit=10):
        jobs = self.search([('state', '=', 'pending')], order='id', limit=limit)
        for job in jobs:
            try:
                with self.env.cr.savepoint():
                    job._process_one()
            except Exception:
                _logger.exception('Could not publish Odoo AI reply for request %s', job.id)
            if not self.env.registry.in_test_mode():
                self.env.cr.commit()
        if self.search_count([('state', '=', 'pending')]):
            self.env.ref('ai_business_integration.cron_ai_discuss_chat')._trigger()
        return len(jobs)
