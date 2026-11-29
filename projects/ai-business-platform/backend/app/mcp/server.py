"""MCP server (official Python SDK, v2 API) exposing a deliberately small, authorised set of tools.

Transport: streamable HTTP, mounted by the main app at /mcp (stateless, JSON responses, so it
works behind several workers). Authentication: `Authorization: Bearer <platform access token>`;
the same JWTs and the same revocation list as the REST API.
"""

from typing import Any

from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer
from redis.asyncio import Redis

from app.config import Settings
from app.core.exceptions import AppError
from app.core.security import decode_access_token
from app.mcp.tools import McpRuntime, register_resources, register_tools
from app.modules.auth.denylist import TokenDenylist

MCP_PATH = "/mcp"


class PlatformTokenVerifier:
    """Validates platform JWTs for the MCP SDK. Any problem = None (the SDK answers 401)."""

    def __init__(self, settings: Settings, redis_getter: Any) -> None:
        self._settings = settings
        self._redis_getter = redis_getter  # callable returning the live Redis client

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            claims = decode_access_token(
                token, secret_key=self._settings.secret_key, algorithm=self._settings.jwt_algorithm
            )
            redis: Redis = self._redis_getter()
            if await TokenDenylist(redis).is_revoked(claims.jti):
                return None
        except AppError:
            return None
        return AccessToken(
            token=token,
            client_id="mcp-client",
            scopes=["mcp"],
            expires_at=int(claims.expires_at.timestamp()),
            subject=str(claims.user_id),
            claims={"jti": claims.jti},
        )


def build_mcp_server(app_state: Any, settings: Settings) -> MCPServer:
    base = settings.public_base_url.rstrip("/")
    server = MCPServer(
        name="ai-business-platform",
        instructions=(
            "Business tools backed by Odoo and a company knowledge base. All calls run with the "
            "permissions of the authenticated user. Changes (quotations) are only PROPOSED and need "
            "human approval in the platform."
        ),
        token_verifier=PlatformTokenVerifier(settings, lambda: app_state.redis),
        auth=AuthSettings(
            issuer_url=base,
            resource_server_url=f"{base}{MCP_PATH}",
            required_scopes=["mcp"],
            # Our verifier validates the platform's own JWTs (signature, expiry, revocation);
            # they carry no RFC 8707 resource claim to compare against.
            validate_token_resource=False,
        ),
    )
    runtime = McpRuntime(app_state)
    register_tools(server, runtime)
    register_resources(server, runtime)
    return server
