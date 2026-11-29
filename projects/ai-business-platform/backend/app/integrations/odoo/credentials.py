"""Encrypted storage of per-user Odoo credentials and the integration log writer."""

import uuid
from collections.abc import Callable

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.integrations.odoo.client import CallRecord, OdooClient, OdooCredentials
from app.integrations.odoo.errors import OdooAuthError, OdooNotLinkedError
from app.core.exceptions import ServiceUnavailableError
from app.modules.integration.models import IntegrationLog, OdooCredential


class SecretCipher:
    """Fernet (AES-128-CBC + HMAC) wrapper. The key comes from the environment."""

    def __init__(self, key: str | None) -> None:
        self._fernet: Fernet | None = None
        if key:
            self._fernet = Fernet(key.encode())

    def _require(self) -> Fernet:
        if self._fernet is None:
            raise ServiceUnavailableError("Credential encryption is not configured")
        return self._fernet

    def encrypt(self, plain: str) -> str:
        return self._require().encrypt(plain.encode()).decode()

    def decrypt(self, token: str) -> str:
        try:
            return self._require().decrypt(token.encode()).decode()
        except InvalidToken:
            # Key rotated or data corrupted: the user must link again.
            raise OdooNotLinkedError("Stored Odoo credentials can no longer be read; link again") from None


class OdooCredentialService:
    def __init__(self, session: AsyncSession, client: OdooClient, cipher: SecretCipher) -> None:
        self._session = session
        self._client = client
        self._cipher = cipher

    async def link(self, user_id: uuid.UUID, login: str, secret: str) -> OdooCredential:
        """Verify the credentials against Odoo FIRST, then store them encrypted."""
        uid = await self._client.authenticate(login, secret)
        encrypted = self._cipher.encrypt(secret)
        row = await self._session.get(OdooCredential, user_id)
        if row is None:
            row = OdooCredential(
                user_id=user_id, odoo_login=login, odoo_uid=uid, encrypted_secret=encrypted
            )
            self._session.add(row)
        else:
            row.odoo_login, row.odoo_uid, row.encrypted_secret = login, uid, encrypted
        await self._session.commit()
        return row

    async def get(self, user_id: uuid.UUID) -> OdooCredential | None:
        return await self._session.get(OdooCredential, user_id)

    async def unlink(self, user_id: uuid.UUID) -> bool:
        row = await self._session.get(OdooCredential, user_id)
        if row is None:
            return False
        await self._session.delete(row)
        await self._session.commit()
        return True

    async def credentials_for(self, user_id: uuid.UUID) -> OdooCredentials:
        row = await self._session.get(OdooCredential, user_id)
        if row is None:
            raise OdooNotLinkedError("Link your Odoo account first (PUT /integrations/odoo/credentials)")
        return OdooCredentials(
            login=row.odoo_login, secret=self._cipher.decrypt(row.encrypted_secret), uid=row.odoo_uid
        )

    async def verify(self, user_id: uuid.UUID) -> OdooCredentials:
        """Check the stored credentials still work (connectivity + credential test)."""
        creds = await self.credentials_for(user_id)
        uid = await self._client.authenticate(creds.login, creds.secret)
        return OdooCredentials(login=creds.login, secret=creds.secret, uid=uid)

    async def mark_invalid(self, user_id: uuid.UUID) -> None:
        """Called when Odoo rejects the stored secret: stop reusing it."""
        await self.unlink(user_id)


def make_log_recorder(
    session_factory: async_sessionmaker[AsyncSession], user_id: uuid.UUID | None
) -> Callable[[CallRecord], object]:
    """Recorder that persists each call in its OWN short transaction.

    Separate from the request's session on purpose: the log must survive even when the request
    fails and rolls back.
    """

    async def record(call: CallRecord) -> None:
        async with session_factory() as session:
            session.add(
                IntegrationLog(
                    direction="outbound",
                    operation=call.operation,
                    correlation_id=call.correlation_id,
                    user_id=user_id,
                    odoo_login=call.odoo_login,
                    status=call.status,
                    http_status=call.http_status,
                    error_code=call.error_code,
                    error_message=call.error_message,
                    duration_ms=call.duration_ms,
                    attempts=call.attempts,
                )
            )
            await session.commit()

    return record


async def list_logs(
    session: AsyncSession, user_id: uuid.UUID | None, limit: int, offset: int
) -> list[IntegrationLog]:
    stmt = select(IntegrationLog).order_by(IntegrationLog.created_at.desc()).limit(limit).offset(offset)
    if user_id is not None:
        stmt = stmt.where(IntegrationLog.user_id == user_id)
    return list((await session.execute(stmt)).scalars())


__all__ = [
    "OdooAuthError",
    "OdooCredentialService",
    "SecretCipher",
    "list_logs",
    "make_log_recorder",
]
