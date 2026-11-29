"""AI provider interface.

Business logic never imports an AI SDK: it depends on this Protocol. That keeps the core
application independent of any vendor, makes every AI feature testable with a fake provider,
and lets provider failures be handled in one place.

Conversation items use the OpenAI Responses "input item" shape because it is the richest
common denominator:
    {"role": "user" | "assistant", "content": "text"}
    {"type": "function_call", "call_id": "...", "name": "...", "arguments": "<json string>"}
    {"type": "function_call_output", "call_id": "...", "output": "<string>"}
"""

from dataclasses import dataclass, field
from typing import Any, Protocol, TypeVar

from pydantic import BaseModel

from app.core.exceptions import AppError, GatewayTimeoutError, ServiceUnavailableError

T = TypeVar("T", bound=BaseModel)


class AIProviderError(AppError):
    status_code = 502
    code = "ai_provider_error"


class AIProviderUnavailable(ServiceUnavailableError):
    """No provider configured, or it cannot be reached."""

    code = "ai_unavailable"


class AIProviderNotConfigured(AIProviderUnavailable):
    """No API key / provider disabled. Not transient: retrying cannot help."""

    code = "ai_not_configured"


class AIProviderTimeout(GatewayTimeoutError):
    code = "ai_timeout"


class AIRateLimited(ServiceUnavailableError):
    code = "ai_rate_limited"


class AIBadOutput(AIProviderError):
    """The model answered, but not with usable structured output (malformed, refused, truncated)."""

    code = "ai_bad_output"


@dataclass(frozen=True)
class Usage:
    model: str
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass(frozen=True)
class ImageInput:
    data: bytes
    mime_type: str  # image/png | image/jpeg


@dataclass(frozen=True)
class StructuredResult[T]:
    parsed: T
    usage: Usage


@dataclass(frozen=True)
class EmbeddingResult:
    vectors: list[list[float]]
    usage: Usage


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]  # JSON Schema


@dataclass(frozen=True)
class ToolCall:
    call_id: str
    name: str
    arguments: str  # raw JSON string as produced by the model: validated by the caller
    # Provider-specific data that must be sent back with this call in later turns (e.g. Gemini's
    # thought signature). Stored verbatim in the conversation item; opaque to everything else.
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ModelTurn:
    text: str | None
    tool_calls: list[ToolCall] = field(default_factory=list)
    usage: Usage = Usage(model="")


class AIProvider(Protocol):
    name: str

    async def extract_structured(
        self,
        *,
        schema: type[T],
        instructions: str,
        text: str | None,
        images: list[ImageInput],
        model: str | None = None,
    ) -> StructuredResult[T]: ...

    async def embed(self, texts: list[str], *, is_query: bool = False) -> EmbeddingResult:
        """`is_query` lets providers that distinguish query/document embeddings (Gemini) use the
        right task type; others ignore it."""
        ...

    async def respond(
        self,
        *,
        instructions: str,
        items: list[dict[str, Any]],
        tools: list[ToolSpec] | None = None,
        model: str | None = None,
    ) -> ModelTurn: ...
