import logging
from collections.abc import AsyncIterator, Awaitable, Callable

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agents.runtime import AgentService
from app.ai.extraction.service import ExtractionService
from app.ai.guardrails.limits import AIGuard
from app.ai.rag.retrieval import OdooAccessCheck
from app.ai.rag.service import IndexingService, KnowledgeService
from app.config import Settings
from app.core.exceptions import AppError, ForbiddenError, UnauthorizedError
from app.core.permissions import PermissionCode
from app.core.security import TokenClaims, decode_access_token
from app.core.storage import LocalFileStorage
from app.integrations.gateway import BusinessGateway
from app.integrations.odoo.client import OdooClient
from app.integrations.odoo.credentials import OdooCredentialService, make_log_recorder
from app.integrations.odoo.errors import OdooNotConfiguredError
from app.integrations.odoo.factory import gateway_for_user
from app.integrations.odoo.gateway import OdooGateway
from app.modules.auth.denylist import TokenDenylist
from app.modules.documents.service import DocumentService
from app.modules.auth.role_service import RoleService
from app.modules.auth.service import AuthService
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService

logger = logging.getLogger(__name__)

# auto_error=False: a missing header must produce OUR uniform 401 body, not FastAPI's default.
bearer_scheme = HTTPBearer(auto_error=False)


def get_app_settings(request: Request) -> Settings:
    """Settings of the running app (set in create_app), so tests can override them."""
    return request.app.state.settings


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    """One AsyncSession per request.

    The session is NOT committed automatically: services decide where the transaction
    boundary is and call `await session.commit()` explicitly. If an exception escapes,
    closing the session rolls back anything uncommitted.
    """
    async with request.app.state.session_factory() as session:
        yield session


def get_auth_service(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
    settings: Settings = Depends(get_app_settings),
) -> AuthService:
    return AuthService(session, TokenDenylist(redis), settings)


async def get_current_claims(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    settings: Settings = Depends(get_app_settings),
    redis: Redis = Depends(get_redis),
) -> TokenClaims:
    """Authenticate the request: valid signature, not expired, not revoked."""
    if credentials is None:
        raise UnauthorizedError("Not authenticated")
    claims = decode_access_token(
        credentials.credentials, secret_key=settings.secret_key, algorithm=settings.jwt_algorithm
    )
    if await TokenDenylist(redis).is_revoked(claims.jti):
        raise UnauthorizedError("Token has been revoked")
    return claims


async def get_current_user(
    claims: TokenClaims = Depends(get_current_claims),
    session: AsyncSession = Depends(get_session),
) -> User:
    """Load the user on every request so that disabling an account takes effect at once."""
    user = await UserRepository(session).get_by_id(claims.user_id)
    if user is None or not user.is_active:
        raise UnauthorizedError("Invalid token")
    return user


def require_permission(*required: PermissionCode) -> Callable[..., Awaitable[User]]:
    """Dependency factory: 401 if not authenticated, 403 unless the user holds ALL of `required`.

    Usage:  current_user: User = Depends(require_permission(PermissionCode.USER_MANAGE))
    Permissions are read from the database on every request (via get_current_user), so
    role changes apply immediately, not at the next login.
    """

    async def checker(user: User = Depends(get_current_user)) -> User:
        missing = [code.value for code in required if code.value not in user.permission_codes]
        if missing:
            # Log what was missing; tell the client only that access is denied.
            logger.warning(
                "permission_denied", extra={"user_id": str(user.id), "missing": missing}
            )
            raise ForbiddenError("You do not have permission to perform this action")
        return user

    return checker


def get_storage(request: Request) -> LocalFileStorage:
    return request.app.state.storage


def get_document_service(
    session: AsyncSession = Depends(get_session),
    storage: LocalFileStorage = Depends(get_storage),
    settings: Settings = Depends(get_app_settings),
) -> DocumentService:
    return DocumentService(session, storage, settings.max_upload_bytes)


def get_odoo_client(request: Request) -> OdooClient:
    client = request.app.state.odoo_client
    if client is None:
        raise OdooNotConfiguredError("The Odoo integration is not configured (ODOO_URL / ODOO_DB)")
    return client


def get_odoo_credential_service(
    request: Request,
    user: User = Depends(require_permission(PermissionCode.ODOO_USE)),
    session: AsyncSession = Depends(get_session),
    client: OdooClient = Depends(get_odoo_client),
) -> OdooCredentialService:
    # Calls made while linking / pinging are logged against the user, like any other call.
    recorder = make_log_recorder(request.app.state.session_factory, user.id)
    return OdooCredentialService(
        session, client.with_recorder(recorder), request.app.state.cipher
    )


async def get_business_gateway(
    request: Request,
    user: User = Depends(require_permission(PermissionCode.ODOO_USE)),
    credential_service: OdooCredentialService = Depends(get_odoo_credential_service),
    client: OdooClient = Depends(get_odoo_client),
) -> BusinessGateway:
    """The gateway for THIS user: it talks to Odoo with the user's own credentials."""
    creds = await credential_service.credentials_for(user.id)
    recorder = make_log_recorder(request.app.state.session_factory, user.id)
    return OdooGateway(client.with_recorder(recorder), creds, request.state.request_id)


def get_extraction_service(request: Request) -> ExtractionService:
    return request.app.state.extraction_service


def get_indexing_service(request: Request) -> IndexingService:
    return request.app.state.indexing_service


def get_knowledge_service(request: Request) -> KnowledgeService:
    return request.app.state.knowledge_service


async def get_optional_gateway(
    request: Request,
    user: User = Depends(get_current_user),
) -> BusinessGateway | None:
    """The user's gateway if they may use Odoo AND have linked an account; otherwise None.

    For features that work without Odoo (knowledge search, the agent's document tools) and
    must not fail just because Odoo is not linked."""
    state = request.app.state
    return await gateway_for_user(
        client=state.odoo_client,
        cipher=state.cipher,
        session_factory=state.session_factory,
        user=user,
        correlation_id=request.state.request_id,
    )


def make_odoo_access_check(gateway: BusinessGateway | None) -> OdooAccessCheck | None:
    """Callback asking Odoo (as the user) which attachments they may read. None = no Odoo link,
    so Odoo-sourced documents are not searchable for this user."""
    if gateway is None:
        return None

    async def check(attachment_ids: list[int]) -> set[int]:
        try:
            return await gateway.readable_attachment_ids(attachment_ids)
        except AppError:
            return set()  # if Odoo cannot be asked, fail closed: expose nothing from Odoo

    return check


async def get_odoo_access_check(
    gateway: BusinessGateway | None = Depends(get_optional_gateway),
) -> OdooAccessCheck | None:
    return make_odoo_access_check(gateway)


def get_agent_service(request: Request) -> AgentService:
    return request.app.state.agent_service


def get_ai_guard(request: Request) -> AIGuard:
    return request.app.state.ai_guard


def enforce_ai_limits(scope: str):
    """Dependency factory: per-user rate limit + daily token budget before an AI call."""

    async def dependency(
        user: User = Depends(get_current_user), guard: AIGuard = Depends(get_ai_guard)
    ) -> None:
        await guard.check(scope, user.id)

    return dependency


def get_user_service(session: AsyncSession = Depends(get_session)) -> UserService:
    return UserService(session)


def get_role_service(session: AsyncSession = Depends(get_session)) -> RoleService:
    return RoleService(session)
