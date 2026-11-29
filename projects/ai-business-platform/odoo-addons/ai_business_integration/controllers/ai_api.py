import json
import logging

from odoo import SUPERUSER_ID, api, http
from odoo.http import request

from ..services.ai_client import PARAM_SECRET, verify_signature

_logger = logging.getLogger(__name__)

CALLBACK_ROUTE = '/ai_integration/api/v1/extraction_callback'


def _error(status, code, message):
    return request.make_json_response({'error': {'code': code, 'message': message}}, status=status)


class AiIntegrationController(http.Controller):

    @http.route(CALLBACK_ROUTE, type='http', auth='none', methods=['POST'], csrf=False, save_session=False,
                readonly=False)
    def extraction_callback(self, **_kwargs):
        """Signed webhook from the AI service (contract section 3).

        Authentication is the HMAC signature only (no Odoo session). The payload is never
        trusted for data: it only triggers a signed GET of the result, which is processed with
        the rights of the user who requested the extraction."""
        httprequest = request.httprequest
        body = httprequest.get_data()
        request_id = httprequest.headers.get('X-Request-Id', '')
        timestamp = httprequest.headers.get('X-Timestamp', '')
        signature = httprequest.headers.get('X-Signature', '')
        header_db = httprequest.headers.get('X-Odoo-Db', '')

        # The database is the one selected by Odoo's own routing (session / dbfilter). A single
        # database must be selectable (dbfilter), otherwise this route is not even reachable.
        dbname = request.db
        if not dbname or (header_db and header_db != dbname):
            return _error(401, 'unauthorized', 'Invalid signature')
        # Superuser environment: needed to read the technical secret parameter and to look the
        # record up by extraction id BEFORE any user is known. Business writes below run with
        # the rights of the requesting user (see account.move._ai_acting_self).
        env = api.Environment(request.cr, SUPERUSER_ID, {})
        secret = env['ir.config_parameter'].get_param(PARAM_SECRET)
        if not secret:
            return _error(503, 'not_configured', 'Shared secret not configured')
        if not verify_signature(secret, signature, timestamp, request_id, 'POST', httprequest.path, body):
            return _error(401, 'unauthorized', 'Invalid signature')

        if env['ai.execution'].search_count([
                ('operation', '=', 'extraction_webhook'), ('request_id', '=', request_id)]):
            return request.make_json_response({'status': 'duplicate'})  # replayed request id

        try:
            payload = json.loads(body or b'')
        except ValueError:
            payload = None
        extraction_id = payload.get('extraction_id') if isinstance(payload, dict) else None
        if not isinstance(extraction_id, str) or not extraction_id \
                or payload.get('status') not in ('needs_review', 'failed'):
            return _error(400, 'bad_request', 'Invalid payload')

        move = env['account.move'].search([('ai_extraction_id', '=', extraction_id)], limit=1)
        if not move:
            return _error(404, 'not_found', 'Unknown extraction')

        # Idempotent: acts only while the extraction is pending/processing.
        move._ai_acting_self()._ai_fetch_result()
        env['ai.execution']._create_log({
            'operation': 'extraction_webhook', 'request_id': request_id, 'http_method': 'POST',
            'endpoint': httprequest.path, 'res_model': 'account.move', 'res_id': move.id,
            'status': 'success', 'http_status': 200,
        })
        return request.make_json_response({'status': 'ok', 'extraction_status': move.ai_extraction_status})
