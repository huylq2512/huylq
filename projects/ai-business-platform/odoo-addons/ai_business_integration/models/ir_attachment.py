from odoo import api, models

from .ai_sync_queue import MAX_SYNC_SIZE

PARAM_SYNC_MODELS = 'ai_business_integration.sync_models'
SYNC_WRITE_FIELDS = {'datas', 'raw', 'db_datas', 'name', 'mimetype', 'res_model', 'res_id'}


class IrAttachment(models.Model):
    """Outbox hooks: only enqueue, never perform HTTP in the user's transaction."""
    _inherit = 'ir.attachment'

    @api.model
    def _ai_sync_models(self):
        # Technical parameter read; ir.config_parameter is not accessible to ordinary users.
        value = self.env['ir.config_parameter'].sudo().get_param(PARAM_SYNC_MODELS) or ''
        return {m.strip() for m in value.split(',') if m.strip()}

    def _ai_syncable(self, sync_models):
        self.ensure_one()
        return bool(
            self.res_model in sync_models and self.res_id and self.type == 'binary'
            and (self.file_size or 0) < MAX_SYNC_SIZE
        )

    @api.model_create_multi
    def create(self, vals_list):
        attachments = super().create(vals_list)
        sync_models = self._ai_sync_models()
        if sync_models and not self.env.context.get('ai_skip_sync'):
            for att in attachments:
                if att._ai_syncable(sync_models):
                    self.env['ai.sync.queue']._enqueue('upsert', att.id, att.name, att.res_model, att.res_id)
        return attachments

    def write(self, vals):
        sync_models = self._ai_sync_models()
        track = bool(sync_models) and not self.env.context.get('ai_skip_sync') and SYNC_WRITE_FIELDS & set(vals)
        before = {}
        if track:
            before = {att.id: att.res_model in sync_models for att in self}
        res = super().write(vals)
        if track:
            queue = self.env['ai.sync.queue']
            for att in self:
                if att._ai_syncable(sync_models):
                    queue._enqueue('upsert', att.id, att.name, att.res_model, att.res_id)
                elif before.get(att.id) and 'res_model' in vals:
                    # moved out of a synchronised model: remove it from the knowledge base
                    queue._enqueue('delete', att.id, att.name, att.res_model, att.res_id)
        return res

    def unlink(self):
        sync_models = self._ai_sync_models()
        if sync_models and not self.env.context.get('ai_skip_sync'):
            queue = self.env['ai.sync.queue']
            for att in self:
                if att.res_model in sync_models and att.type == 'binary':
                    queue._enqueue('delete', att.id, att.name, att.res_model, att.res_id)
        return super().unlink()
