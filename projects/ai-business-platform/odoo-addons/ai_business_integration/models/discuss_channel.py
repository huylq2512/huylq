"""A separate Odoo AI contact in the native Discuss inbox and chat menu."""

from datetime import timedelta

from markupsafe import Markup, escape

from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from odoo.tools import html2plaintext
from ..services.chat_tools import chat_context_key


class DiscussChannel(models.Model):
    _inherit = 'discuss.channel'

    ai_chat_owner_id = fields.Many2one(
        'res.users', copy=False, readonly=True, index=True, groups='base.group_system', ondelete='cascade')

    @api.model
    def _ai_get_or_create_chat(self):
        user = self.env.user
        if not user.active or not user._is_internal():
            raise AccessError(_("Odoo AI is available to internal users only."))
        bot = self.env.ref('ai_business_integration.partner_odoo_ai')
        channel = self.channel_get([bot.id], pin=False)
        # Narrow sudo only marks the private channel; it is never used for business lookups.
        if not channel.sudo().ai_chat_owner_id:
            channel.sudo().write({'ai_chat_owner_id': user.id})
            channel._ai_post_reply(_(
                "Xin chào! Tôi là Odoo AI. Bạn có thể hỏi về sản phẩm, giá, tồn kho, khách hàng "
                "hoặc đơn bán hàng. Ví dụ: 'Có sản phẩm ghế văn phòng không?'\n"
                "Tôi tra cứu theo quyền tài khoản của bạn. Chat này hiện chỉ tra cứu, không thay đổi dữ liệu."))
        if channel.sudo().ai_chat_owner_id != user:
            raise AccessError(_("This Odoo AI conversation belongs to another user."))
        return channel

    @api.model
    def action_open_ai_chat(self):
        return self._ai_get_or_create_chat()._get_access_action()

    @api.model
    def _ai_setup_existing_chats(self):
        for user in self.env['res.users'].sudo().search([('active', '=', True), ('share', '=', False)]):
            self.with_user(user)._ai_get_or_create_chat()

    def _ai_post_reply(self, text):
        self.ensure_one()
        body = Markup('<p>%s</p>') % escape(text).replace('\n', Markup('<br/>'))
        return self.sudo().with_context(ai_chat_skip=True).message_post(
            author_id=self.env.ref('ai_business_integration.partner_odoo_ai').id,
            body=body, message_type='comment', subtype_xmlid='mail.mt_comment', silent=True)

    def _message_post_after_hook(self, message, msg_vals):
        result = super()._message_post_after_hook(message, msg_vals)
        self.ensure_one()
        if self.env.context.get('ai_chat_skip') or message.message_type != 'comment':
            return result
        owner = self.sudo().ai_chat_owner_id
        if not owner or owner != self.env.user or message.author_id != owner.partner_id:
            return result
        bot = self.env.ref('ai_business_integration.partner_odoo_ai')
        if self.channel_type != 'chat' or set(self.sudo().channel_partner_ids.ids) != {bot.id, owner.partner_id.id}:
            return result
        text = html2plaintext(message.body or '').strip()
        if not text:
            self._ai_post_reply(_("Hãy nhập câu hỏi bằng chữ để tôi tra cứu giúp bạn."))
            return result
        if len(text) > 4000:
            self._ai_post_reply(_("Câu hỏi quá dài. Hãy giới hạn trong 4.000 ký tự."))
            return result
        jobs = self.env['ai.chat.request'].sudo()
        if jobs.search_count([('user_id', '=', owner.id),
                              ('create_date', '>=', fields.Datetime.now() - timedelta(minutes=1))]) >= 5:
            self._ai_post_reply(_("Bạn đang gửi quá nhanh. Hãy chờ một phút rồi thử lại."))
            return result
        companies = self.env.companies.ids  # Validate allowed_company_ids in the sender's environment.
        jobs.create({
            'channel_id': self.id, 'user_id': owner.id, 'request_message_id': message.id,
            'question': text, 'company_ids': [(6, 0, companies)],
            'company_id': self.env.company.id,
            'company_key': chat_context_key(self.env),
        })
        self._ai_post_reply(_("Tôi đã nhận câu hỏi, đang tra cứu dữ liệu cho bạn…"))
        cron = self.env.ref('ai_business_integration.cron_ai_discuss_chat', raise_if_not_found=False)
        if cron:
            cron.sudo()._trigger()
        return result
