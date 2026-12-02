from datetime import timedelta

from odoo import api, fields, models


class AiExecution(models.Model):
    """Audit log of every call between Odoo and the AI service. No secret, no document content."""
    _name = 'ai.execution'
    _description = 'AI Execution Log'
    _order = 'id desc'
    _rec_name = 'name'

    name = fields.Char(compute='_compute_name', store=True)
    request_id = fields.Char(string='Request ID', index=True, readonly=True)
    user_id = fields.Many2one('res.users', string='User', readonly=True, index=True, ondelete='set null')
    login = fields.Char(readonly=True)
    operation = fields.Selection([
        ('ping', 'Connection test'),
        ('discuss_chat', 'Odoo AI chat'),
        ('extraction_start', 'Extraction start'),
        ('extraction_fetch', 'Extraction fetch'),
        ('extraction_webhook', 'Extraction webhook'),
        ('sync_upsert', 'Document sync (upsert)'),
        ('sync_delete', 'Document sync (delete)'),
        ('quotation_created', 'Quotation created'),
        ('request', 'Other'),
    ], required=True, readonly=True, index=True)
    http_method = fields.Char(string='Method', readonly=True)
    endpoint = fields.Char(readonly=True)
    res_model = fields.Char(string='Model', readonly=True)
    res_id = fields.Integer(string='Record ID', readonly=True)
    status = fields.Selection([('success', 'Success'), ('error', 'Error')], required=True, readonly=True, index=True)
    http_status = fields.Integer(string='HTTP status', readonly=True)
    attempts = fields.Integer(readonly=True)
    duration = fields.Float(string='Duration (s)', digits=(16, 3), readonly=True)
    error = fields.Text(readonly=True)

    @api.depends('operation', 'request_id')
    def _compute_name(self):
        labels = dict(self._fields['operation']._description_selection(self.env))
        for rec in self:
            rec.name = '%s %s' % (labels.get(rec.operation, rec.operation or ''), (rec.request_id or '')[:8])

    @api.model
    def _create_log(self, vals):
        """Create a log row. Callers run this as superuser on purpose: users cannot write logs."""
        return self.create(vals)

    @api.autovacuum
    def _gc_old_logs(self):
        limit = fields.Datetime.now() - timedelta(days=90)
        self.search([('create_date', '<', limit)], limit=5000).unlink()
