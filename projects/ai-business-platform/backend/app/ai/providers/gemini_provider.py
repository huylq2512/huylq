"""Google Gemini implementation of AIProvider using the official `google-genai` SDK.

Uses documented calls only: `aio.models.generate_content` (structured output through
`response_schema`, function calling through `FunctionDeclaration`) and `aio.models.embed_content`.
Conversation items (OpenAI-Responses style, see providers/base.py) are converted to Gemini
`Content` objects here, so the rest of the platform does not know which vendor is in use.

SDK exceptions are translated to our typed errors; API keys never appear in messages.
"""

import base64
import json
import logging
import math
import uuid
from typing import Any

import httpx
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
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


def _translate(exc: Exception) -> Exception:
    if isinstance(exc, httpx.TimeoutException):
        return AIProviderTimeout("The AI provider did not answer in time")
    if isinstance(exc, (httpx.NetworkError, httpx.TransportError)):
        return AIProviderUnavailable("Cannot reach the AI provider")
    if isinstance(exc, genai_errors.APIError):
        code = getattr(exc, "code", None)
        if code == 429:
            return AIRateLimited("The AI provider is rate limiting requests; try again shortly")
        if code in (401, 403):
            logger.error("gemini_authentication_failed", extra={"status": code})
            return AIProviderNotConfigured("The AI provider rejected the API key")
        if code in (408, 504):
            return AIProviderTimeout("The AI provider did not answer in time")
        if code in (500, 502, 503):
            # Overloaded / temporarily unavailable: transient, callers may retry with backoff.
            logger.warning("gemini_unavailable", extra={"status": code, "detail": str(getattr(exc, "message", ""))[:200]})
            return AIProviderUnavailable("The AI provider is temporarily unavailable")
        logger.warning("gemini_api_error", extra={"status": code})
        return AIProviderError(f"The AI provider returned an error (HTTP {code})")
    return exc


def _usage(model: str, meta: Any) -> Usage:
    if meta is None:
        return Usage(model=model)
    out = int(getattr(meta, "candidates_token_count", 0) or 0) + int(getattr(meta, "thoughts_token_count", 0) or 0)
    return Usage(model=model, input_tokens=int(getattr(meta, "prompt_token_count", 0) or 0), output_tokens=out)


def _parse_args(raw: str) -> dict[str, Any]:
    try:
        value = json.loads(raw or "{}")
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def to_contents(items: list[dict[str, Any]]) -> list[types.Content]:
    """Convert conversation items to Gemini contents (consecutive same-role turns are merged)."""
    names: dict[str, str] = {}  # call_id -> function name (Gemini has no call ids of its own)
    contents: list[types.Content] = []

    def add(role: str, part: types.Part) -> None:
        if contents and contents[-1].role == role:
            contents[-1].parts.append(part)  # type: ignore[union-attr]
        else:
            contents.append(types.Content(role=role, parts=[part]))

    for item in items:
        kind = item.get("type")
        if kind == "function_call":
            names[item["call_id"]] = item["name"]
            signature = item.get("thought_signature")
            add(
                "model",
                types.Part(
                    function_call=types.FunctionCall(name=item["name"], args=_parse_args(item.get("arguments", ""))),
                    # Gemini 3 rejects a function-call turn that lacks the signature it issued.
                    thought_signature=base64.b64decode(signature) if signature else None,
                ),
            )
        elif kind == "function_call_output":
            raw = item.get("output", "")
            try:
                parsed = json.loads(raw)
            except ValueError:
                parsed = None
            response = parsed if isinstance(parsed, dict) else {"output": parsed if parsed is not None else raw}
            add("user", types.Part.from_function_response(name=names.get(item["call_id"], "tool"), response=response))
        elif item.get("role") == "assistant":
            add("model", types.Part(text=str(item.get("content", ""))))
        else:
            add("user", types.Part(text=str(item.get("content", ""))))
    return contents


class GeminiProvider:
    name = "gemini"

    def __init__(
        self,
        api_key: str,
        *,
        model: str,
        embedding_model: str,
        embedding_dimensions: int,
        timeout: float,
        max_retries: int,
    ) -> None:
        self._client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                api_version="v1beta",  # structured output (JSON mode) is only enabled on v1beta
                timeout=int(timeout * 1000),  # milliseconds
                retry_options=types.HttpRetryOptions(attempts=max_retries + 1),
            ),
        )
        self._model = model
        self._embedding_model = embedding_model
        self._dimensions = embedding_dimensions

    async def aclose(self) -> None:
        await self._client.aio.aclose()

    async def extract_structured(
        self,
        *,
        schema: type[T],
        instructions: str,
        text: str | None,
        images: list[ImageInput],
        model: str | None = None,
    ) -> StructuredResult[T]:
        model = model or self._model
        parts: list[types.Part] = []
        if text:
            parts.append(types.Part(text=text))
        for image in images:
            parts.append(types.Part.from_bytes(data=image.data, mime_type=image.mime_type))
        if not parts:
            raise AIBadOutput("There is nothing to extract from")
        config = types.GenerateContentConfig(
            system_instruction=instructions,
            temperature=0,
            response_mime_type="application/json",
            response_schema=schema,
            # Reading fields off a document needs no "thinking"; without this the 2.5 models spend
            # a minute of hidden reasoning tokens (slow and billed) on every invoice.
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        )
        try:
            response = await self._client.aio.models.generate_content(
                model=model, contents=[types.Content(role="user", parts=parts)], config=config
            )
        except Exception as exc:
            raise _translate(exc) from None
        parsed = response.parsed
        if not isinstance(parsed, schema):
            # The SDK could not build the object; try the raw JSON ourselves before giving up.
            try:
                parsed = schema.model_validate_json(response.text or "")
            except (ValidationError, ValueError):
                raise AIBadOutput("The model did not return data matching the schema") from None
        return StructuredResult(parsed=parsed, usage=_usage(model, response.usage_metadata))

    async def embed(self, texts: list[str], *, is_query: bool = False) -> EmbeddingResult:
        config = types.EmbedContentConfig(
            output_dimensionality=self._dimensions,
            task_type="RETRIEVAL_QUERY" if is_query else "RETRIEVAL_DOCUMENT",
        )
        try:
            response = await self._client.aio.models.embed_content(
                model=self._embedding_model, contents=texts, config=config
            )
        except Exception as exc:
            raise _translate(exc) from None
        vectors = []
        for embedding in response.embeddings or []:
            values = list(embedding.values or [])
            # Reduced-size Gemini embeddings are not unit length: normalise for stable scores.
            norm = math.sqrt(sum(v * v for v in values)) or 1.0
            vectors.append([v / norm for v in values])
        if len(vectors) != len(texts):
            raise AIBadOutput("The embedding service returned an unexpected number of vectors")
        tokens = sum(max(1, len(t) // 4) for t in texts)  # the API does not report embedding tokens
        return EmbeddingResult(vectors=vectors, usage=Usage(model=self._embedding_model, input_tokens=tokens))

    async def respond(
        self,
        *,
        instructions: str,
        items: list[dict[str, Any]],
        tools: list[ToolSpec] | None = None,
        model: str | None = None,
    ) -> ModelTurn:
        model = model or self._model
        # A bounded amount of reasoning keeps agent turns responsive and cost predictable.
        config_args: dict[str, Any] = {
            "system_instruction": instructions,
            "thinking_config": types.ThinkingConfig(thinking_budget=1024),
        }
        if tools:
            config_args["tools"] = [
                types.Tool(
                    function_declarations=[
                        types.FunctionDeclaration(
                            name=t.name, description=t.description, parameters_json_schema=t.parameters
                        )
                        for t in tools
                    ]
                )
            ]
            # We run tools ourselves (permissions, approvals, logging): never let the SDK do it.
            config_args["automatic_function_calling"] = types.AutomaticFunctionCallingConfig(disable=True)
        try:
            response = await self._client.aio.models.generate_content(
                model=model, contents=to_contents(items), config=types.GenerateContentConfig(**config_args)
            )
        except Exception as exc:
            raise _translate(exc) from None
        text_parts: list[str] = []
        calls: list[ToolCall] = []
        candidate = (response.candidates or [None])[0]
        for part in (candidate.content.parts or []) if candidate and candidate.content else []:
            if part.function_call is not None:
                fc = part.function_call
                extra = {"thought_signature": base64.b64encode(part.thought_signature).decode()} if part.thought_signature else {}
                calls.append(ToolCall(call_id=fc.id or f"call_{uuid.uuid4().hex[:12]}", name=fc.name or "", arguments=json.dumps(dict(fc.args or {}), ensure_ascii=False), extra=extra))
            elif part.text and not getattr(part, "thought", False):
                text_parts.append(part.text)
        return ModelTurn(text="".join(text_parts).strip() or None, tool_calls=calls, usage=_usage(model, response.usage_metadata))
