"""Errors raised by the Odoo integration, mapped to uniform HTTP error bodies.

Odoo's own error classes (AccessError, MissingError, UserError...) are translated here so the
rest of the application never deals with raw JSON-RPC error payloads or stack traces.
"""

from app.core.exceptions import (
    AppError,
    BadGatewayError,
    ConflictError,
    ForbiddenError,
    GatewayTimeoutError,
    NotFoundError,
    ServiceUnavailableError,
)


class OdooNotConfiguredError(ServiceUnavailableError):
    code = "odoo_not_configured"


class OdooNotLinkedError(ConflictError):
    """The user has not linked an Odoo account yet."""

    code = "odoo_not_linked"


class OdooAuthError(AppError):
    """Odoo rejected the stored credentials (wrong login/password/API key, revoked key)."""

    status_code = 424  # Failed Dependency: not the caller's FastAPI login that failed
    code = "odoo_authentication_failed"


class OdooAccessError(ForbiddenError):
    """Odoo's ACL or record rules deny the operation for this user."""

    code = "odoo_access_denied"


class OdooNotFoundError(NotFoundError):
    code = "odoo_not_found"


class OdooValidationError(AppError):
    """Odoo business validation refused the operation (UserError / ValidationError)."""

    status_code = 422
    code = "odoo_validation_error"


class OdooUnavailableError(ServiceUnavailableError):
    code = "odoo_unavailable"


class OdooTimeoutError(GatewayTimeoutError):
    code = "odoo_timeout"


class OdooUpstreamError(BadGatewayError):
    code = "odoo_error"
