"""Builds the per-user Odoo gateway. Shared by REST dependencies, the agent and MCP."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.exceptions import AppError
from app.core.permissions import PermissionCode
from app.integrations.odoo.client import OdooClient
from app.integrations.odoo.credentials import OdooCredentialService, SecretCipher, make_log_recorder
from app.integrations.odoo.gateway import OdooGateway
from app.modules.users.models import User


async def gateway_for_user(
    *,
    client: OdooClient | None,
    cipher: SecretCipher,
    session_factory: async_sessionmaker[AsyncSession],
    user: User,
    correlation_id: str | None = None,
) -> OdooGateway | None:
    """The user's own gateway, or None when Odoo is not configured, the user may not use it,
    or they have not linked an account. Calls are made with THEIR credentials and logged."""
    if client is None or PermissionCode.ODOO_USE.value not in user.permission_codes:
        return None
    async with session_factory() as session:
        try:
            creds = await OdooCredentialService(session, client, cipher).credentials_for(user.id)
        except AppError:
            return None
    recorder = make_log_recorder(session_factory, user.id)
    return OdooGateway(client.with_recorder(recorder), creds, correlation_id or uuid.uuid4().hex)
