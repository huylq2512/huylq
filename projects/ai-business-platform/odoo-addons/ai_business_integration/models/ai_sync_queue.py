import logging
import uuid
from datetime import timedelta

from odoo import api, fields, models

from ..services.ai_client import AiClient, AiClientError

_logger = logging.getLogger(__name__)

MAX_SYNC_ATTEMPTS = 6
MAX_SYNC_SIZE = 20 * 1024 * 1024
SYNC_BATCH = 50


class AiSyncQueue(models.Model):
    """Outbox of attachment changes to send to the AI knowledge base."""
    _name = 'ai.sync.queue'
    _description = 'AI Document Sync Queue'
    _order = 'id'

    odoo_attachment_id = fields.Integer(string='Attachment ID', required=True, index=True)
    name = fields.Char(string='File name')
    res_model = fields.Char(string='Model')
    res_id = fields.Integer(string='Record ID')
    event = fields.Selection([('upsert', 'Upsert'), ('delete', 'Delete')], required=True)
    state = fields.Selection([
        ('pending', 'Pending'), ('sent', 'Sent'), ('failed', 'Failed'), ('skipped', 'Skipped'),
    ], default='pending', required=True, index=True)
    request_id = fields.Char(string='Request ID', default=lambda self: str(uuid.uuid4()), copy=False, readonly=True)
    attempts = fields.Integer(readonly=True)
    next_try = fields.Datetime(default=fields.Datetime.now, index=True)
    last_error = fields.Text(readonly=True)
    result = fields.Char(string='AI service answer', readonly=True)

    # -- enqueue (called from ir.attachment overrides, inside the user's transaction, no HTTP) --
    @api.model
    def _enqueue(self, event, attachment_id, name=False, res_model=False, res_id=0):
        """Add an item, merging with a still-pending item of the same attachment.

        Runs as superuser: the user who edits an attachment has no right on the outbox, and the
        row only holds ids/names. It never exposes or alters the attachment itself."""
        queue = self.sudo()
        pending = queue.search([('odoo_attachment_id', '=', attachment_id), ('state', '=', 'pending')])
        if event == 'upsert':
            if pending.filtered(lambda q: q.event == 'upsert'):
                return pending[:1]  # content is read at send time
        else:
            pending.filtered(lambda q: q.event == 'upsert').write({'state': 'skipped', 'last_error': 'attachment deleted'})
            if pending.filtered(lambda q: q.event == 'delete'):
                return pending[:1]
        return queue.create({
            'odoo_attachment_id': attachment_id, 'event': event, 'name': name,
            'res_model': res_model, 'res_id': res_id,
        })

    # -- sending ---------------------------------------------------------------
    def _send_one(self):
        """Send this item. HTTP happens here, never in a user transaction (cron only)."""
        self.ensure_one()
        client = AiClient(self.env, login='cron')
        try:
            if self.event == 'upsert':
                attachment = self.env['ir.attachment'].browse(self.odoo_attachment_id).exists()
                if not attachment:
                    self.write({'state': 'skipped', 'last_error': 'attachment no longer exists'})
                    return
                if (attachment.file_size or 0) > MAX_SYNC_SIZE:
                    self.write({'state': 'skipped', 'last_error': 'attachment larger than 20 MB'})
                    return
                payload = client.sync_document('upsert', attachment.id, attachment, request_id=self.request_id)
            else:
                payload = client.sync_document('delete', self.odoo_attachment_id, request_id=self.request_id)
        except AiClientError as exc:
            attempts = self.attempts + 1
            message = str(exc.args[0]) if exc.args else str(exc)
            if exc.retryable and attempts < MAX_SYNC_ATTEMPTS:
                delay = min(60 * 2 ** (attempts - 1), 3600)
                self.write({'attempts': attempts, 'last_error': message,
                            'next_try': fields.Datetime.now() + timedelta(seconds=delay)})
            else:
                self.write({'attempts': attempts, 'last_error': message, 'state': 'failed'})
            return
        self.write({'state': 'sent', 'attempts': self.attempts + 1, 'last_error': False,
                    'result': payload.get('status')})

    @api.model
    def _cron_process_queue(self, limit=SYNC_BATCH):
        # Cron runs as the system user: it reads attachments to push them to the knowledge base.
        items = self.search([('state', '=', 'pending'), ('next_try', '<=', fields.Datetime.now())],
                            order='id', limit=limit)
        for item in items:
            try:
                with self.env.cr.savepoint():
                    item._send_one()
            except Exception:
                _logger.exception("AI sync item %s crashed", item.id)
            if not self.env.registry.in_test_mode():
                self.env.cr.commit()
        return len(items)

    def action_retry(self):
        self.filtered(lambda q: q.state == 'failed').write({'state': 'pending', 'attempts': 0, 'next_try': fields.Datetime.now()})

    @api.autovacuum
    def _gc_done_items(self):
        limit = fields.Datetime.now() - timedelta(days=30)
        self.search([('state', 'in', ('sent', 'skipped')), ('write_date', '<', limit)], limit=5000).unlink()
