"""The tool registry: a STATIC whitelist of what the AI may do.

The model can only name tools that exist here; it cannot register new ones, pass arbitrary
model names or SQL, or reach anything not listed. Every call is validated against the tool's
Pydantic schema and the user's permissions before the handler runs.
"""

import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ai.providers.base import ToolSpec
from app.ai.rag.retrieval import OdooAccessCheck
from app.ai.rag.service import KnowledgeService
from app.core.permissions import PermissionCode
from app.integrations.gateway import BusinessGateway
from app.modules.users.models import User


@dataclass
class ToolContext:
    user: User
    request_id: str
    session_factory: async_sessionmaker[AsyncSession]
    knowledge: KnowledgeService
    gateway: BusinessGateway | None = None
    odoo_access_check: OdooAccessCheck | None = None
    idempotency_key: str | None = None  # set when executing an approved action


Handler = Callable[[ToolContext, Any], Awaitable[Any]]


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    params: type[BaseModel]
    handler: Handler
    permissions: tuple[PermissionCode, ...]
    sensitive: bool = False  # changes data: needs human approval bound to the exact arguments
    summarize: Callable[[Any], str] | None = None  # human-readable proposal for approvals


@dataclass
class ToolRegistry:
    tools: dict[str, Tool] = field(default_factory=dict)

    def register(self, tool: Tool) -> None:
        if tool.name in self.tools:
            raise ValueError(f"duplicate tool: {tool.name}")
        self.tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self.tools.get(name)

    def allowed_for(self, user: User) -> list[Tool]:
        granted = user.permission_codes
        return [t for t in self.tools.values() if all(p.value in granted for p in t.permissions)]

    def specs_for(self, user: User) -> list[ToolSpec]:
        return [
            ToolSpec(name=t.name, description=t.description, parameters=t.params.model_json_schema())
            for t in self.allowed_for(user)
        ]


def new_idempotency_key() -> str:
    return uuid.uuid4().hex
