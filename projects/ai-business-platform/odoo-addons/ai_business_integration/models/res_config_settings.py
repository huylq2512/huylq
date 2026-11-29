from odoo import fields, models, _

from ..services.ai_client import AiClient, AiClientError


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    ai_api_base_url = fields.Char(string='AI service URL', config_parameter='ai_business_integration.api_base_url')
    ai_shared_secret = fields.Char(string='Shared secret', config_parameter='ai_business_integration.shared_secret')
    ai_callback_base_url = fields.Char(
        string='Odoo URL for callbacks', config_parameter='ai_business_integration.callback_base_url',
        help="URL under which the AI service can reach this Odoo (e.g. http://host.docker.internal:8069). "
             "Leave empty to rely on polling only.")
    ai_sync_models = fields.Char(
        string='Synchronised models', config_parameter='ai_business_integration.sync_models',
        help="Comma separated model names whose attachments are synchronised (e.g. account.move,sale.order). "
             "Empty = nothing is synchronised.")

    def action_ai_test_connection(self):
        self.execute()  # save the values first
        try:
            AiClient(self.env).ping()
        except AiClientError as exc:
            message, kind = str(exc.args[0]), 'danger'
        else:
            message, kind = _("Connection to the AI service works."), 'success'
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': message, 'type': kind, 'sticky': False}}
