"""Anthropic Claude implementation of AIProvider using the official `anthropic` SDK.

- Structured extraction uses a FORCED tool call whose input schema is the Pydantic model's JSON
  schema (the documented way to get schema-shaped JSON), then validates with Pydantic.
- Function calling maps onto `tool_use` / `tool_result` blocks. A batch of parallel calls stays
  one assistant message and its results one user message (same grouping rule as the Gemini
  adapter), because the API requires every tool_use to be answered in the very next user turn.
- Claude has NO embedding API: `embed` raises "not configured"; the factory pairs this provider
  with an embedding provider (see factory.py).
- `base_url` lets the SDK talk to an Anthropic-compatible gateway instead of api.anthropic.com.
"""

import json
import logging
from typing import Any

import anthropic
from anthropic import AsyncAnthropic
from pydantic import ValidationError

from app.ai.providers.base import (
    AIBadOutput,
    AIProviderError,
    AIProviderNotConfigured,
    AIProviderTimeout,
    AIProviderUnavailable,
    AIRateLimited,
    EmbeddingResult,
    ImageInput,
    ModelTurn,
    StructuredResult,
    T,
    ToolCall,
    ToolSpec,
    Usage,
)

logger = logging.getLogger(__name__)

EXTRACTION_TOOL = "record_extraction"
EXTRACTION_MAX_TOKENS = 8192
CHAT_MAX_TOKENS = 4096


def _translate(exc: Exception) -> Exception:
    if isinstance(exc, anthropic.APITimeoutError):
        return AIProviderTimeout("The AI provider did not answer in time")
    if isinstance(exc, anthropic.APIConnectionError):
        return AIProviderUnavailable("Cannot reach the AI provider")
    if isinstance(exc, anthropic.RateLimitError):
        return AIRateLimited("The AI provider is rate limiting requests; try again shortly")
    if isinstance(exc, (anthropic.AuthenticationError, anthropic.PermissionDeniedError)):
        logger.error("anthropic_authentication_failed")  # configuration problem; never echo details
        return AIProviderNotConfigured("The AI provider rejected the API key")
    if isinstance(exc, anthropic.APIStatusError):
        status = getattr(exc, "status_code", None)
        if status in (500, 502, 503, 529):  # 529 = overloaded
            return AIProviderUnavailable("The AI provider is temporarily unavailable")
        logger.warning("anthropic_status_error", extra={"status": status})
        return AIProviderError(f"The AI provider returned an error (HTTP {status})")
    return exc


def _usage(model: str, usage: Any) -> Usage:
    if usage is None:
        return Usage(model=model)
    return Usage(
        model=model,
        input_tokens=int(getattr(usage, "input_tokens", 0) or 0),
        output_tokens=int(getattr(usage, "output_tokens", 0) or 0),
    )


def _parse_args(raw: str) -> dict[str, Any]:
    try:
        value = json.loads(raw or "{}")
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def to_messages(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Conversation items -> Anthropic messages (consecutive same-role content is merged)."""
    messages: list[dict[str, Any]] = []

    def add(role: str, block: dict[str, Any]) -> None:
        if messages and messages[-1]["role"] == role:
            messages[-1]["content"].append(block)
        else:
            messages.append({"role": role, "content": [block]})

    for item in items:
        kind = item.get("type")
        if kind == "function_call":
            add("assistant", {"type": "tool_use", "id": item["call_id"], "name": item["name"], "input": _parse_args(item.get("arguments", ""))})
        elif kind == "function_call_output":
            add("user", {"type": "tool_result", "tool_use_id": item["call_id"], "content": str(item.get("output", ""))})
        elif item.get("role") == "assistant":
            add("assistant", {"type": "text", "text": str(item.get("content", ""))})
        else:
            add("user", {"type": "text", "text": str(item.get("content", ""))})
    return messages


class ClaudeProvider:
    name = "claude"

    def __init__(
        self,
        api_key: str,
        *,
        model: str,
        extraction_model: str | None = None,
        base_url: str | None = None,
        timeout: float = 60.0,
        max_retries: int = 2,
    ) -> None:
        kwargs: dict[str, Any] = {"api_key": api_key, "timeout": timeout, "max_retries": max_retries}
        if base_url:
            kwargs["base_url"] = base_url
        self._client = AsyncAnthropic(**kwargs)
        self._model = model
        self._extraction_model = extraction_model or model

    async def aclose(self) -> None:
        await self._client.close()

    async def extract_structured(
        self,
        *,
        schema: type[T],
        instructions: str,
        text: str | None,
        images: list[ImageInput],
        model: str | None = None,
    ) -> StructuredResult[T]:
        import base64

        model = model or self._extraction_model
        content: list[dict[str, Any]] = []
        for image in images:
            content.append({"type": "image", "source": {"type": "base64", "media_type": image.mime_type, "data": base64.b64encode(image.data).decode()}})
        if text:
            content.append({"type": "text", "text": text})
        if not content:
            raise AIBadOutput("There is nothing to extract from")
        tool = {
            "name": EXTRACTION_TOOL,
            "description": "Record the data extracted from the document, exactly following the schema.",
            "input_schema": schema.model_json_schema(),
        }
        try:
            response = await self._client.messages.create(
                model=model,
                max_tokens=EXTRACTION_MAX_TOKENS,
                system=instructions,
                messages=[{"role": "user", "content": content}],
                tools=[tool],
                tool_choice={"type": "tool", "name": EXTRACTION_TOOL},  # forced: always schema-shaped JSON
            )
        except Exception as exc:
            raise _translate(exc) from None
        if getattr(response, "stop_reason", None) == "max_tokens":
            raise AIBadOutput("The AI answer was cut off")
        block = next((b for b in response.content if getattr(b, "type", None) == "tool_use" and b.name == EXTRACTION_TOOL), None)
        if block is None:
            raise AIBadOutput("The model did not return structured data")
        try:
            parsed = schema.model_validate(block.input)
        except ValidationError:
            raise AIBadOutput("The model did not return data matching the schema") from None
        return StructuredResult(parsed=parsed, usage=_usage(model, response.usage))

    async def embed(self, texts: list[str], *, is_query: bool = False) -> EmbeddingResult:
        raise AIProviderNotConfigured("Claude has no embedding API; configure an embedding provider (Gemini or OpenAI)")

    async def respond(
        self,
        *,
        instructions: str,
        items: list[dict[str, Any]],
        tools: list[ToolSpec] | None = None,
        model: str | None = None,
    ) -> ModelTurn:
        model = model or self._model
        kwargs: dict[str, Any] = {}
        if tools:
            kwargs["tools"] = [{"name": t.name, "description": t.description, "input_schema": t.parameters} for t in tools]
        try:
            response = await self._client.messages.create(
                model=model, max_tokens=CHAT_MAX_TOKENS, system=instructions, messages=to_messages(items), **kwargs
            )
        except Exception as exc:
            raise _translate(exc) from None
        text_parts: list[str] = []
        calls: list[ToolCall] = []
        for block in response.content:
            kind = getattr(block, "type", None)
            if kind == "text" and block.text:
                text_parts.append(block.text)
            elif kind == "tool_use":
                calls.append(ToolCall(call_id=block.id, name=block.name, arguments=json.dumps(dict(block.input or {}), ensure_ascii=False)))
        return ModelTurn(text="".join(text_parts).strip() or None, tool_calls=calls, usage=_usage(model, response.usage))
