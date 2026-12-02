import logging
import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from redis.asyncio import Redis

import httpx

from app.ai.agents.runtime import AgentService
from app.ai.extraction.service import ExtractionService
from app.ai.guardrails.limits import AIGuard, QuotaGuard, RateLimiter
from app.ai.monitoring.service import AIMonitor
from app.ai.tools.definitions import build_registry
from mcp.server.transport_security import TransportSecuritySettings

from app.mcp.server import build_mcp_server
from app.ai.providers.factory import build_provider, build_odoo_chat_provider
from app.ai.rag.service import IndexingService, KnowledgeService
from app.api.routes import (
    agent,
    auth,
    documents,
    extractions,
    health,
    ai_usage,
    knowledge,
    odoo_inbound,
    odoo_integration,
    roles,
    users,
)
from app.integrations.odoo.callbacks import ExtractionCallback, origin_of
from app.integrations.odoo.client import OdooClient
from app.integrations.odoo.credentials import SecretCipher
from app.config import Settings, get_settings
from app.core.database import create_engine, create_session_factory
from app.core.exceptions import register_exception_handlers
from app.core.logging import request_id_ctx, setup_logging
from app.core.rawbody import RawBodyMiddleware
from app.core.storage import LocalFileStorage

logger = logging.getLogger("app.request")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Create long-lived resources at startup and release them at shutdown.

    Engine and Redis client are created lazily (no connection is opened here), so the app
    starts even if a dependency is down; /health/ready reports it instead.
    """
    settings: Settings = app.state.settings
    app.state.engine = create_engine(settings.database_url)
    app.state.session_factory = create_session_factory(app.state.engine)
    # Timeouts: a dead Redis must fail fast, not hang every request that touches it.
    app.state.storage = LocalFileStorage(settings.storage_dir)
    app.state.cipher = SecretCipher(settings.credential_encryption_key)
    odoo_http = httpx.AsyncClient()
    app.state.odoo_client = (
        OdooClient(
            base_url=settings.odoo_url,
            db=settings.odoo_db,
            http=odoo_http,
            timeout=settings.odoo_timeout_seconds,
            max_retries=settings.odoo_max_retries,
        )
        if settings.odoo_url and settings.odoo_db
        else None  # the app runs fine without Odoo; Odoo endpoints answer 503
    )
    app.state.redis = Redis.from_url(
        settings.redis_url, socket_connect_timeout=2, socket_timeout=2
    )
    app.state.provider = build_provider(settings)
    app.state.monitor = AIMonitor(
        app.state.session_factory, app.state.provider.name, settings.ai_model_prices
    )
    app.state.odoo_chat_provider = build_odoo_chat_provider(settings, app.state.provider)
    app.state.odoo_chat_monitor = AIMonitor(
        app.state.session_factory, app.state.odoo_chat_provider.name, settings.ai_model_prices
    )
    allowed_origins = {o.lower() for o in settings.odoo_callback_allowed_origins}
    if settings.odoo_url:
        allowed_origins.add(origin_of(settings.odoo_url))
    app.state.extraction_service = ExtractionService(
        session_factory=app.state.session_factory,
        storage=app.state.storage,
        provider=app.state.provider,
        monitor=app.state.monitor,
        max_retries=settings.ai_max_retries,
        on_finished=ExtractionCallback(odoo_http, settings.odoo_integration_shared_secret, allowed_origins),
    )
    app.state.indexing_service = IndexingService(
        session_factory=app.state.session_factory,
        storage=app.state.storage,
        provider=app.state.provider,
        monitor=app.state.monitor,
        embedding_model=settings.active_embedding_model,
    )
    app.state.knowledge_service = KnowledgeService(
        provider=app.state.provider, monitor=app.state.monitor
    )
    app.state.ai_guard = AIGuard(
        RateLimiter(app.state.redis, settings.ai_rate_limit_per_minute),
        QuotaGuard(app.state.monitor, settings.ai_daily_token_limit),
    )
    app.state.agent_service = AgentService(
        session_factory=app.state.session_factory,
        provider=app.state.provider,
        monitor=app.state.monitor,
        registry=build_registry(),
        knowledge=app.state.knowledge_service,
        guard=app.state.ai_guard,
        max_steps=settings.agent_max_steps,
        tool_timeout=settings.agent_tool_timeout_seconds,
        memory_items=settings.agent_memory_items,
        approval_ttl_minutes=settings.approval_ttl_minutes,
    )
    app.state.tool_registry = app.state.agent_service._registry  # one registry for REST, agent, MCP
    mcp_app = app.state.mcp_app
    try:
        requeued = await app.state.extraction_service.requeue_interrupted()
        if requeued:
            logging.getLogger(__name__).info("extractions_requeued", extra={"count": requeued})
        # A mounted sub-application's own lifespan is not run by Starlette: run it here.
        async with mcp_app.router.lifespan_context(mcp_app):
            yield
    finally:
        await app.state.extraction_service.wait_idle()
        await app.state.indexing_service.wait_idle()
        if app.state.odoo_chat_provider is not app.state.provider and hasattr(app.state.odoo_chat_provider, "aclose"):
            await app.state.odoo_chat_provider.aclose()
        if hasattr(app.state.provider, "aclose"):
            await app.state.provider.aclose()
        await odoo_http.aclose()
        await app.state.redis.aclose()
        await app.state.engine.dispose()


def create_app(settings: Settings | None = None) -> FastAPI:
    """App factory: lets tests build an app with their own settings.

    Run with:  uvicorn app.main:create_app --factory
    """
    settings = settings or get_settings()
    setup_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        # hide interactive docs in production; keep them in dev/test
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.settings = settings
    register_exception_handlers(app)
    # Added first = innermost: keeps the raw bytes of signed Odoo requests (see core/rawbody.py).
    app.add_middleware(
        RawBodyMiddleware,
        path_prefix=f"{settings.api_prefix}/odoo-integration",
        max_bytes=settings.max_upload_bytes + 1024 * 1024,
    )

    @app.middleware("http")
    async def request_context(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # Accept a caller-supplied id for tracing across services, else generate one.
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        request.state.request_id = request_id
        token = request_id_ctx.set(request_id)
        start = time.perf_counter()
        try:
            response = await call_next(request)
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            logger.info(
                "request_completed",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                },
            )
        finally:
            request_id_ctx.reset(token)
        response.headers["X-Request-ID"] = request_id
        return response

    app.include_router(health.router)
    app.include_router(auth.router, prefix=settings.api_prefix)
    app.include_router(users.router, prefix=settings.api_prefix)
    app.include_router(roles.router, prefix=settings.api_prefix)
    app.include_router(documents.router, prefix=settings.api_prefix)
    app.include_router(odoo_integration.router, prefix=settings.api_prefix)
    app.include_router(extractions.router, prefix=settings.api_prefix)
    app.include_router(knowledge.router, prefix=settings.api_prefix)
    app.include_router(agent.router, prefix=settings.api_prefix)
    app.include_router(odoo_inbound.router, prefix=settings.api_prefix)
    app.include_router(ai_usage.router, prefix=settings.api_prefix)

    # MCP server (streamable HTTP, stateless). It reads app.state lazily, so it can be built now;
    # its own lifespan (session manager) is started from ours.
    mcp_server = build_mcp_server(app.state, settings)
    app.state.mcp_app = mcp_server.streamable_http_app(
        streamable_http_path="/",
        stateless_http=True,
        json_response=True,
        transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=True, allowed_hosts=settings.mcp_allowed_hosts
        ),
    )
    app.mount("/mcp", app.state.mcp_app)
    return app
