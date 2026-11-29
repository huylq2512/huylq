import logging
import uuid
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError

from ..services.ai_client import AiClient, AiClientError, MAX_FILE_SIZE, SUPPORTED_MIMETYPES

_logger = logging.getLogger(__name__)

GROUP_AI_USER = 'ai_business_integration.group_ai_user'
CALLBACK_PATH = '/ai_integration/api/v1/extraction_callback'
PARAM_CALLBACK_BASE_URL = 'ai_business_integration.callback_base_url'
MAX_SEND_ATTEMPTS = 5            # cron-level re-sends of a POST that could not be delivered
EXTRACTION_MAX_AGE = timedelta(hours=24)
POLL_BATCH = 50


class AccountMove(models.Model):
    _inherit = 'account.move'

    ai_extraction_status = fields.Selection([
        ('none', 'Not extracted'),
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('needs_review', 'Needs review'),
        ('failed', 'Failed'),
        ('applied', 'Applied'),
    ], string='AI extraction', default='none', copy=False, index=True, readonly=True)
    ai_extraction_id = fields.Char(string='AI extraction ID', copy=False, index=True, readonly=True)
    ai_request_id = fields.Char(string='AI request ID', copy=False, readonly=True)
    ai_attachment_id = fields.Many2one(
        'ir.attachment', string='AI source document', copy=False, ondelete='set null',
        domain="[('res_model', '=', 'account.move'), ('res_id', '=', id), ('mimetype', 'in', ('application/pdf', 'image/png', 'image/jpeg'))]",
        help="Document sent to the AI service. Leave empty to use the first PDF/image attachment.")
    ai_requested_by = fields.Many2one('res.users', string='AI requested by', copy=False, readonly=True)
    ai_requested_at = fields.Datetime(string='AI requested at', copy=False, readonly=True)
    ai_extraction_result = fields.Json(string='AI extraction result', copy=False, readonly=True)
    ai_extraction_issues = fields.Json(string='AI extraction issues', copy=False, readonly=True)
    ai_extraction_issues_display = fields.Text(compute='_compute_ai_extraction_issues_display')
    ai_extraction_error = fields.Text(string='AI extraction error', copy=False, readonly=True)
    ai_send_attempts = fields.Integer(copy=False, readonly=True)
    ai_next_retry = fields.Datetime(copy=False, readonly=True)
    ai_has_attachment = fields.Boolean(compute='_compute_ai_has_attachment')

    # ------------------------------------------------------------------
    # computes
    # ------------------------------------------------------------------
    @api.depends('ai_extraction_issues')
    def _compute_ai_extraction_issues_display(self):
        for move in self:
            lines = []
            for issue in move.ai_extraction_issues or []:
                if isinstance(issue, dict):
                    lines.append('[%s] %s: %s' % (issue.get('severity', ''), issue.get('code', ''), issue.get('message', '')))
            move.ai_extraction_issues_display = '\n'.join(lines)

    @api.depends('attachment_ids')
    def _compute_ai_has_attachment(self):
        for move in self:
            move.ai_has_attachment = bool(move.id and move._ai_supported_attachments())

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------
    def _ai_check_user(self):
        if not self.env.user.has_group(GROUP_AI_USER):
            raise AccessError(_("You are not allowed to use the AI invoice extraction."))

    def _ai_supported_attachments(self):
        self.ensure_one()
        if not self.id:
            return self.env['ir.attachment']
        return self.env['ir.attachment'].search([
            ('res_model', '=', 'account.move'), ('res_id', '=', self.id),
            ('mimetype', 'in', list(SUPPORTED_MIMETYPES)), ('type', '=', 'binary'),
        ], order='id').filtered(lambda a: 0 < (a.file_size or 0) <= MAX_FILE_SIZE)

    def _ai_acting_self(self):
        """The record seen with the rights of the user who started the extraction, so that
        background processing never gives more rights than the user has. Falls back to the
        current environment (the system user in cron) if that user is gone or lost the group."""
        self.ensure_one()
        user = self.ai_requested_by
        if user and user.active and user.has_group(GROUP_AI_USER):
            return self.with_user(user)
        return self

    def _ai_client(self):
        login = self.ai_requested_by.login if self.ai_requested_by else None
        return AiClient(self.env, login=login)

    def _ai_callback_url(self):
        base = (self.env['ir.config_parameter'].sudo().get_param(PARAM_CALLBACK_BASE_URL) or '').strip().rstrip('/')
        return base + CALLBACK_PATH if base else None

    def _ai_note(self, message):
        self.message_post(body=message, subtype_xmlid='mail.mt_note')

    # ------------------------------------------------------------------
    # start extraction
    # ------------------------------------------------------------------
    def action_ai_extract(self):
        self.ensure_one()
        self._ai_check_user()
        self.check_access('write')
        if self.move_type != 'in_invoice' or self.state != 'draft':
            raise UserError(_("AI extraction is only available on draft vendor bills."))
        if self.ai_extraction_status in ('pending', 'processing') and self.ai_extraction_id:
            raise UserError(_("An AI extraction is already in progress for this bill."))
        attachment = self.ai_attachment_id
        if attachment:
            if attachment not in self._ai_supported_attachments():
                raise UserError(_("The selected document must be a PDF, PNG or JPEG attached to this bill (max 20 MB)."))
        else:
            attachment = self._ai_supported_attachments()[:1]
            if not attachment:
                raise UserError(_("Attach a PDF or image (PNG/JPEG, max 20 MB) to this bill first."))
        # Same attachment, delivery still pending: retry with the SAME request id (idempotent).
        resend = (self.ai_extraction_status == 'pending' and not self.ai_extraction_id
                  and self.ai_request_id and self.ai_attachment_id == attachment)
        vals = {
            'ai_attachment_id': attachment.id,
            'ai_extraction_status': 'pending',
        }
        if not resend:
            vals.update({
                'ai_request_id': str(uuid.uuid4()),
                'ai_requested_by': self.env.uid,
                'ai_requested_at': fields.Datetime.now(),
                'ai_extraction_id': False,
                'ai_extraction_result': False,
                'ai_extraction_issues': False,
                'ai_extraction_error': False,
                'ai_send_attempts': 0,
                'ai_next_retry': False,
            })
        self.write(vals)
        sent = self._ai_send_extraction()
        if sent:
            message, kind = _("The document was sent to the AI service. The result will appear here when ready."), 'success'
        else:
            message, kind = self.ai_extraction_error or _("The extraction could not be started."), 'warning'
        return {
            'type': 'ir.actions.client', 'tag': 'display_notification',
            'params': {'title': _("AI extraction"), 'message': message, 'type': kind, 'sticky': kind != 'success',
                       'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'}},
        }

    def _ai_send_extraction(self):
        """POST the document (asynchronous 202). Idempotent: nothing is sent twice once an
        extraction id is known, and a re-send reuses the stored request id. Never raises
        AiClientError: failures are stored on the record."""
        self.ensure_one()
        if self.ai_extraction_id:
            return True
        attachment = self.ai_attachment_id
        if not attachment or not self.ai_request_id:
            self._ai_handle_send_failure(UserError(_("No source document selected.")), retryable=False)
            return False
        try:
            payload = self._ai_client().start_extraction(
                attachment, odoo_model='account.move', odoo_res_id=self.id,
                callback_url=self._ai_callback_url(), request_id=self.ai_request_id)
        except AiClientError as exc:
            self._ai_handle_send_failure(exc, retryable=exc.retryable)
            return False
        status = payload['status']
        self.write({
            'ai_extraction_id': payload['extraction_id'],
            'ai_extraction_status': status if status in ('pending', 'processing') else 'pending',
            'ai_extraction_error': False,
            'ai_next_retry': False,
        })
        self._ai_note(_("Document sent to the AI service (extraction %s).", payload['extraction_id'][:8]))
        return True

    def _ai_handle_send_failure(self, exc, retryable):
        message = str(exc.args[0]) if exc.args else str(exc)
        attempts = self.ai_send_attempts + 1
        if retryable and attempts < MAX_SEND_ATTEMPTS:
            delay = min(60 * 2 ** (attempts - 1), 1800)
            self.write({
                'ai_extraction_status': 'pending', 'ai_send_attempts': attempts,
                'ai_extraction_error': message,
                'ai_next_retry': fields.Datetime.now() + timedelta(seconds=delay),
            })
            if attempts == 1:
                self._ai_note(_("The AI service could not be reached: %s The send will be retried automatically.", message))
        else:
            self.write({'ai_extraction_status': 'failed', 'ai_send_attempts': attempts,
                        'ai_extraction_error': message, 'ai_next_retry': False})
            self._ai_note(_("AI extraction failed: %s", message))

    # ------------------------------------------------------------------
    # result handling (webhook + cron)
    # ------------------------------------------------------------------
    def _ai_fetch_result(self):
        """GET the extraction and update the record. Replay-safe: only acts while the extraction
        is pending/processing. Returns True when the record reached a final state."""
        self.ensure_one()
        if self.ai_extraction_status not in ('pending', 'processing') or not self.ai_extraction_id:
            return False
        try:
            payload = self._ai_client().get_extraction(self.ai_extraction_id, 'account.move', self.id)
        except AiClientError as exc:
            if exc.http_status == 404:
                self.write({'ai_extraction_status': 'failed',
                            'ai_extraction_error': _("The AI service does not know this extraction.")})
                self._ai_note(_("AI extraction failed: the AI service does not know this extraction."))
                return True
            _logger.warning("AI extraction fetch failed for move %s: %s", self.id, exc.args[0] if exc.args else exc)
            return False  # transient: the cron will try again
        status = payload['status']
        issues = payload.get('issues') or []
        if status in ('pending', 'processing'):
            if status != self.ai_extraction_status:
                self.write({'ai_extraction_status': status})
            return False
        if status == 'needs_review':
            self.write({'ai_extraction_status': 'needs_review', 'ai_extraction_result': payload['result'],
                        'ai_extraction_issues': issues, 'ai_extraction_error': False})
            self._ai_note(_("AI extraction is ready for review (%s issue(s) reported).", len(issues)))
        else:
            error = payload.get('error')
            if isinstance(error, dict):
                error = error.get('message') or error.get('code')
            error = str(error or _("The AI service could not extract this document."))
            self.write({'ai_extraction_status': 'failed', 'ai_extraction_issues': issues,
                        'ai_extraction_error': error})
            self._ai_note(_("AI extraction failed: %s", error))
        return True

    @api.model
    def _cron_ai_process_extractions(self, limit=POLL_BATCH):
        """Fallback for lost webhooks and retry of undelivered sends (runs as the system user,
        but each record is processed with the rights of the user who requested it)."""
        now = fields.Datetime.now()
        moves = self.search([('ai_extraction_status', 'in', ('pending', 'processing'))],
                            order='ai_requested_at, id', limit=limit)
        processed = 0
        for move in moves:
            try:
                with self.env.cr.savepoint():
                    move = move._ai_acting_self()
                    if move.ai_requested_at and now - move.ai_requested_at > EXTRACTION_MAX_AGE:
                        move.write({'ai_extraction_status': 'failed',
                                    'ai_extraction_error': _("Timed out waiting for the AI service.")})
                        move._ai_note(_("AI extraction failed: timed out waiting for the AI service."))
                    elif not move.ai_extraction_id:
                        if not move.ai_next_retry or move.ai_next_retry <= now:
                            move._ai_send_extraction()
                    else:
                        move._ai_fetch_result()
                processed += 1
            except Exception:
                _logger.exception("AI extraction processing crashed for move %s", move.id)
            if not self.env.registry.in_test_mode():
                self.env.cr.commit()
        return processed

    # ------------------------------------------------------------------
    # review
    # ------------------------------------------------------------------
    def action_ai_review(self):
        self.ensure_one()
        self._ai_check_user()
        if self.ai_extraction_status != 'needs_review' or not self.ai_extraction_result:
            raise UserError(_("There is no extraction waiting for review on this bill."))
        wizard = self.env['ai.extraction.wizard']._create_from_move(self)
        return {
            'type': 'ir.actions.act_window', 'name': _("Review AI extraction"),
            'res_model': 'ai.extraction.wizard', 'res_id': wizard.id,
            'view_mode': 'form', 'target': 'new',
        }
