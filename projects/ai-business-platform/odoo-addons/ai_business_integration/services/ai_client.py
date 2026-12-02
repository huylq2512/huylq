"""HTTP client for the AI service (contract: docs/03-odoo-fastapi-contract.md).

* Every request is signed with HMAC-SHA256 using the shared secret.
* Retries only on timeouts, connection errors and 5xx, max 3 attempts, with the
  SAME X-Request-Id (so a retried POST is idempotent on the other side).
* Every call is written to ``ai.execution`` (no secret, no document content).
* ``_send`` is the single place that touches the network: patch it in tests.
"""
import hashlib
import hmac
import json
import logging
import time
import uuid
from urllib.parse import quote, urlsplit

import requests

from odoo import SUPERUSER_ID, api, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

API_PREFIX = '/api/v1/odoo-integration'
PARAM_BASE_URL = 'ai_business_integration.api_base_url'
PARAM_SECRET = 'ai_business_integration.shared_secret'
CONNECT_TIMEOUT = 5
READ_TIMEOUT = 30
MAX_ATTEMPTS = 3
BACKOFF_SECONDS = (1, 2)
TIMESTAMP_TOLERANCE = 300
MAX_FILE_SIZE = 20 * 1024 * 1024
EXTRACTION_STATUSES = ('pending', 'processing', 'needs_review', 'failed')
SUPPORTED_MIMETYPES = ('application/pdf', 'image/png', 'image/jpeg')


# --------------------------------------------------------------------------
# Signing helpers (pure functions)
# --------------------------------------------------------------------------
def body_digest(body):
    return hashlib.sha256(body or b'').hexdigest()


def sign_request(secret, timestamp, request_id, method, path, body):
    """HMAC_SHA256(secret, "{ts}.{request_id}.{METHOD}.{path}.{sha256_hex(body)}") as lowercase hex."""
    message = '%s.%s.%s.%s.%s' % (timestamp, request_id, method.upper(), path, body_digest(body))
    return hmac.new(secret.encode('utf-8'), message.encode('utf-8'), hashlib.sha256).hexdigest()


def verify_signature(secret, signature, timestamp, request_id, method, path, body,
                     now=None, tolerance=TIMESTAMP_TOLERANCE):
    """True only for a correct signature and a fresh timestamp (constant-time compare)."""
    if not (secret and signature and timestamp and request_id):
        return False
    try:
        ts = int(timestamp)
    except (TypeError, ValueError):
        return False
    if abs((time.time() if now is None else now) - ts) > tolerance:
        return False
    expected = sign_request(secret, timestamp, request_id, method, path, body)
    return hmac.compare_digest(expected.encode('ascii'), str(signature).strip().lower().encode('utf-8', 'replace'))


# --------------------------------------------------------------------------
# Exceptions: all are UserError so the UI shows them readably
# --------------------------------------------------------------------------
class AiClientError(UserError):
    retryable = False
    http_status = None


class AiConfigError(AiClientError):
    """Missing or invalid configuration (URL / secret)."""


class AiTimeoutError(AiClientError):
    retryable = True


class AiConnectionError(AiClientError):
    retryable = True


class AiServerError(AiClientError):
    retryable = True


class AiAuthError(AiClientError):
    """401: bad signature, stale timestamp (clock drift) or wrong secret."""


class AiRequestError(AiClientError):
    """Other 4xx: the request was refused."""


class AiResponseError(AiClientError):
    """The service answered 2xx but the payload is not what the contract says."""


# --------------------------------------------------------------------------
# Network boundary
# --------------------------------------------------------------------------
def _send(prepared, timeout):
    """The ONLY function performing network I/O. Patch it in tests."""
    with requests.Session() as session:
        return session.send(prepared, timeout=timeout, allow_redirects=False)


def _sleep(seconds):
    time.sleep(seconds)


def _short(text, limit=300):
    text = (text or '').strip()
    return text if len(text) <= limit else text[:limit] + '...'


class AiClient:

    def __init__(self, env, login=None):
        self.env = env
        self.login = login or env.user.login or ''

    # -- configuration ------------------------------------------------------
    def _config(self):
        # ir.config_parameter is not readable by business users; this narrow sudo only reads
        # two technical parameters. The secret is only used to build the HMAC.
        params = self.env['ir.config_parameter'].sudo()
        base_url = (params.get_param(PARAM_BASE_URL) or '').strip().rstrip('/')
        secret = params.get_param(PARAM_SECRET) or ''
        if not base_url:
            raise AiConfigError(_("The AI service URL is not configured (Settings > AI Integration)."))
        parts = urlsplit(base_url)
        if parts.scheme not in ('http', 'https') or not parts.netloc:
            raise AiConfigError(_("The AI service URL is invalid: it must start with http:// or https://."))
        if not secret:
            raise AiConfigError(_("The shared secret for the AI service is not configured (Settings > AI Integration)."))
        if not parts.path.rstrip('/').endswith(API_PREFIX):
            base_url += API_PREFIX
        return base_url, secret

    # -- audit log ----------------------------------------------------------
    def _log(self, operation, request_id, method, path, started, status, http_status,
             attempts, error, res_model=False, res_id=0):
        """Write the audit row with a separate cursor so it survives a rollback of the user's
        transaction. Running as superuser is intentional and limited to creating this log row:
        users have no create right on ai.execution. Nothing secret or document-related is stored."""
        try:
            with self.env.registry.cursor() as cr:
                env = api.Environment(cr, SUPERUSER_ID, {})
                env['ai.execution']._create_log({
                    'operation': operation,
                    'request_id': request_id,
                    'user_id': self.env.uid if self.env.uid != SUPERUSER_ID else False,
                    'login': self.login,
                    'http_method': method,
                    'endpoint': path,
                    'res_model': res_model or False,
                    'res_id': res_id or 0,
                    'status': status,
                    'http_status': http_status or 0,
                    'attempts': attempts,
                    'duration': round(time.monotonic() - started, 3),
                    'error': _short(error, 1000) if error else False,
                })
        except Exception:  # the audit log must never break the business flow
            _logger.exception("Could not write the AI execution log")

    # -- core ----------------------------------------------------------------
    def request(self, method, endpoint, *, fields=None, file=None, operation='request',
                request_id=None, res_model=False, res_id=0, expected=(200, 202),
                max_attempts=MAX_ATTEMPTS):
        """Send a signed request and return the decoded JSON object.

        :param fields: dict of simple form fields (sent as multipart/form-data)
        :param file: tuple (filename, bytes, mimetype) sent as part ``file``
        """
        started = time.monotonic()
        request_id = request_id or str(uuid.uuid4())
        path = None
        attempts = 0
        try:
            base_url, secret = self._config()
            url = base_url + endpoint
            path = urlsplit(url).path
            prepared = self._prepare(method, url, request_id, fields, file)
            for attempts in range(1, max_attempts + 1):
                try:
                    result, http_status = self._attempt(prepared, secret, request_id, method, path, expected)
                except AiClientError as exc:
                    if not exc.retryable or attempts >= max_attempts:
                        raise
                    _sleep(BACKOFF_SECONDS[attempts - 1])
                    continue
                self._log(operation, request_id, method, path, started, 'success', http_status,
                          attempts, False, res_model, res_id)
                return result
        except AiClientError as exc:
            self._log(operation, request_id, method, path or endpoint, started, 'error',
                      exc.http_status, attempts, exc.args[0] if exc.args else str(exc), res_model, res_id)
            raise

    def _prepare(self, method, url, request_id, fields, file):
        parts = [(key, (None, str(value))) for key, value in (fields or {}).items() if value is not None]
        if file:
            filename, content, mimetype = file
            parts.append(('file', (filename, content, mimetype)))
        prepared = requests.Request(method.upper(), url, files=parts or None).prepare()
        prepared.headers['X-Request-Id'] = request_id
        prepared.headers['X-Odoo-Db'] = self.env.cr.dbname
        prepared.headers['X-Odoo-Login'] = quote(self.login, safe="@._-+")
        prepared.headers['Accept'] = 'application/json'
        return prepared

    def _attempt(self, prepared, secret, request_id, method, path, expected):
        body = prepared.body or b''
        if isinstance(body, str):
            body = body.encode('utf-8')
        timestamp = str(int(time.time()))  # fresh per attempt, the request id stays the same
        prepared.headers['X-Timestamp'] = timestamp
        prepared.headers['X-Signature'] = sign_request(secret, timestamp, request_id, method, path, body)
        try:
            response = _send(prepared, (CONNECT_TIMEOUT, READ_TIMEOUT))
        except requests.exceptions.Timeout:
            raise AiTimeoutError(_("The AI service did not answer in time (timeout).")) from None
        except requests.exceptions.RequestException as exc:
            raise AiConnectionError(_("Cannot reach the AI service (%s).", type(exc).__name__)) from None
        status = response.status_code
        if status >= 500:
            exc = AiServerError(_("The AI service is temporarily unavailable (HTTP %s).", status))
            exc.http_status = status
            raise exc
        if status == 401:
            exc = AiAuthError(_("The AI service rejected the request signature (HTTP 401). "
                                "Check the shared secret and that the server clocks are in sync."))
            exc.http_status = status
            raise exc
        if status not in expected:
            exc = AiRequestError(_("The AI service refused the request (HTTP %(status)s): %(message)s",
                                   status=status, message=self._error_message(response)))
            exc.http_status = status
            raise exc
        try:
            payload = json.loads(response.content or b'')
        except (ValueError, TypeError):
            payload = None
        if not isinstance(payload, dict):
            exc = AiResponseError(_("The AI service returned an invalid response (not a JSON object)."))
            exc.http_status = status
            raise exc
        return payload, status

    @staticmethod
    def _error_message(response):
        try:
            error = json.loads(response.content or b'').get('error')
            if isinstance(error, dict):
                return _short(str(error.get('message') or error.get('code') or ''))
        except (ValueError, TypeError, AttributeError):
            pass
        return _("no details")

    # -- contract operations --------------------------------------------------
    def ping(self):
        payload = self.request('GET', '/ping', operation='ping', expected=(200,))
        if payload.get('status') != 'ok':
            raise AiResponseError(_("Unexpected ping answer from the AI service."))
        return payload

    def start_extraction(self, attachment, *, odoo_model, odoo_res_id, callback_url=None,
                         request_id=None):
        """POST /extractions (202). Returns the validated payload with ``extraction_id``."""
        mimetype = attachment.mimetype
        if mimetype not in SUPPORTED_MIMETYPES:
            raise AiRequestError(_("Unsupported document type '%s': use a PDF, PNG or JPEG file.", mimetype))
        content = attachment.raw or b''
        if not content:
            raise AiRequestError(_("The attachment is empty."))
        if len(content) > MAX_FILE_SIZE:
            raise AiRequestError(_("The attachment is larger than 20 MB."))
        fields = {
            'odoo_model': odoo_model,
            'odoo_res_id': odoo_res_id,
            'odoo_attachment_id': attachment.id,
            'callback_url': callback_url or None,
        }
        payload = self.request(
            'POST', '/extractions', fields=fields, file=(attachment.name or 'document', content, mimetype),
            operation='extraction_start', request_id=request_id, res_model=odoo_model, res_id=odoo_res_id,
            expected=(200, 202))
        extraction_id = payload.get('extraction_id')
        if not extraction_id or not isinstance(extraction_id, str):
            raise AiResponseError(_("The AI service answer has no extraction id."))
        if payload.get('status') not in EXTRACTION_STATUSES:
            raise AiResponseError(_("The AI service answer has an unknown status."))
        return payload

    def get_extraction(self, extraction_id, res_model=False, res_id=0):
        """GET /extractions/{id}. Returns a validated payload."""
        payload = self.request(
            'GET', '/extractions/%s' % quote(str(extraction_id), safe=''), operation='extraction_fetch',
            res_model=res_model, res_id=res_id, expected=(200,))
        status = payload.get('status')
        if status not in EXTRACTION_STATUSES:
            raise AiResponseError(_("The AI service answer has an unknown status."))
        if status == 'needs_review':
            result = payload.get('result')
            if not isinstance(result, dict) or not isinstance(result.get('lines', []), list):
                raise AiResponseError(_("The extraction result is malformed."))
        if not isinstance(payload.get('issues') or [], list):
            raise AiResponseError(_("The extraction issues are malformed."))
        return payload

    def chat_turn(self, items, request_id=None, allowed_tools=None):
        turn_data = {'items': items}
        if allowed_tools is not None:
            turn_data['allowed_tools'] = allowed_tools
        payload = self.request(
            'POST', '/chat/turn', fields={'payload': json.dumps(turn_data, ensure_ascii=False)},
            # The model SDK already retries. Do not multiply its calls on a timeout/503.
            operation='discuss_chat', request_id=request_id, expected=(200,), max_attempts=1)
        if not isinstance(payload.get('reply'), str) or not isinstance(payload.get('tool_calls'), list):
            raise AiResponseError(_("Invalid AI chat reply."))
        if len(payload['tool_calls']) > 5:
            raise AiResponseError(_("Too many AI tool calls."))
        from .chat_tools import READ_TOOLS

        for call in payload['tool_calls']:
            if not isinstance(call, dict) or call.get('name') not in READ_TOOLS:
                raise AiResponseError(_("The AI requested an unsupported tool."))
            if not isinstance(call.get('call_id'), str) or not isinstance(call.get('arguments'), str):
                raise AiResponseError(_("Invalid AI tool call."))
            try:
                arguments = json.loads(call['arguments'])
            except (ValueError, TypeError):
                raise AiResponseError(_("Invalid AI tool arguments.")) from None
            if not isinstance(arguments, dict):
                raise AiResponseError(_("Invalid AI tool arguments."))
            extra = call.get('extra') or {}
            call['extra'] = {k: v for k, v in extra.items() if k == 'thought_signature' and isinstance(v, str)}
        return payload

    def sync_document(self, event, attachment_id, attachment=None, request_id=None):
        """POST /documents/sync. ``attachment`` is required for 'upsert'."""
        fields = {'event': event, 'odoo_attachment_id': attachment_id}
        file = None
        if event == 'upsert':
            content = attachment.raw or b''
            if len(content) > MAX_FILE_SIZE:
                raise AiRequestError(_("The attachment is larger than 20 MB."))
            fields.update({
                'name': attachment.name,
                'mimetype': attachment.mimetype,
                'checksum': attachment.checksum,
                'write_date': attachment.write_date.isoformat() if attachment.write_date else '',
                'res_model': attachment.res_model,
                'res_id': attachment.res_id,
            })
            file = (attachment.name or 'document', content, attachment.mimetype or 'application/octet-stream')
        payload = self.request(
            'POST', '/documents/sync', fields=fields, file=file, operation='sync_%s' % event,
            request_id=request_id, res_model='ir.attachment', res_id=attachment_id, expected=(200, 202))
        if payload.get('status') not in ('queued', 'unchanged', 'deleted', 'not_found'):
            raise AiResponseError(_("Unexpected answer to the document sync."))
        return payload
