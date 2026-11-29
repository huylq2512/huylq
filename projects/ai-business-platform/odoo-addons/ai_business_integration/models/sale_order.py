from odoo import api, fields, models, _


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    ai_generated = fields.Boolean(string='Created by AI', copy=False, readonly=True,
                                  help="Set by the AI integration when the quotation was created from a chat request.")
    ai_execution_id = fields.Many2one('ai.execution', string='AI execution', copy=False, readonly=True,
                                      ondelete='set null')
    ai_request_ref = fields.Char(string='AI request reference', copy=False, readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        for order in orders.filtered('ai_generated'):
            if not order.ai_execution_id:
                # Audit row written as superuser: users cannot create log entries themselves.
                order.ai_execution_id = self.env['ai.execution'].sudo()._create_log({
                    'operation': 'quotation_created',
                    'request_id': order.ai_request_ref or False,
                    'user_id': self.env.uid,
                    'login': self.env.user.login,
                    'res_model': 'sale.order',
                    'res_id': order.id,
                    'status': 'success',
                }).id
            order.message_post(
                body=_("Quotation created by the AI integration on behalf of %(user)s. Please review it before sending.",
                       user=self.env.user.name),
                subtype_xmlid='mail.mt_note')
        return orders
