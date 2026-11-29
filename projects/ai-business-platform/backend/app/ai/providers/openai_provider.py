"""OpenAI implementation of AIProvider using the official SDK (Responses API + Embeddings).

Only documented SDK calls are used: `responses.parse` (Structured Outputs from a Pydantic
model), `responses.create` (function calling) and `embeddings.create`. SDK-level retries with
backoff are enabled; SDK exceptions are translated into our own typed errors so no vendor type
leaks out of this module and no API key can appear in an error message.
"""

import base64
import logging
from typing import Any

import openai
from openai import AsyncOpenAI

from app.ai.providers.base import (
    AIBadOutput,
    AIProviderError,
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
    if isinstance(exc, openai.APITimeoutError):
        return AIProviderTimeout("The AI provider did not answer in time")
    if isinstance(exc, openai.RateLimitError):
        return AIRateLimited("The AI provider is rate limiting requests; try again shortly")
    if isinstance(exc, openai.APIConnectionError):
        return AIProviderUnavailable("Cannot reach the AI provider")
    if isinstance(exc, (openai.LengthFinishReasonError, openai.ContentFilterFinishReasonError)):
        return AIBadOutput("The AI answer was cut off or filtered")
    if isinstance(exc, openai.AuthenticationError):
        logger.error("openai_authentication_failed")  # configuration problem, never leak details
        return AIProviderUnavailable("The AI provider is not correctly configured")
    if isinstance(exc, openai.APIStatusError):
        logger.warning("openai_status_error", extra={"status": exc.status_code})
        return AIProviderError(f"The AI provider returned an error (HTTP {exc.status_code})")
    return exc


def _usage(model: str, usage: Any) -> Usage:
    if usage is None:
        return Usage(model=model)
    return Usage(
        model=model,
        input_tokens=int(getattr(usage, "input_tokens", 0) or 0),
        output_tokens=int(getattr(usage, "output_tokens", 0) or 0),
    )


class OpenAIProvider:
    name = "openai"

    def __init__(
        self,
        api_key: str,
        *,
        extraction_model: str,
        chat_model: str,
        embedding_model: str,
        embedding_dimensions: int,
        timeout: float,
        max_retries: int,
    ) -> None:
        self._client = AsyncOpenAI(api_key=api_key, timeout=timeout, max_retries=max_retries)
        self._extraction_model = extraction_model
        self._chat_model = chat_model
        self._embedding_model = embedding_model
        self._dimensions = embedding_dimensions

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
        model = model or self._extraction_model
        content: list[dict[str, Any]] = []
        if text:
            content.append({"type": "input_text", "text": text})
        for image in images:
            encoded = base64.b64encode(image.data).decode()
            content.append(
                {"type": "input_image", "image_url": f"data:{image.mime_type};base64,{encoded}"}
            )
        if not content:
            raise AIBadOutput("There is nothing to extract from")
        try:
            response = await self._client.responses.parse(
                model=model,
                instructions=instructions,
                input=[{"role": "user", "content": content}],
                text_format=schema,
                store=False,  # do not keep customer documents at the provider
                temperature=0,
            )
        except Exception as exc:
            raise _translate(exc) from None
        if response.output_parsed is None:
            raise AIBadOutput("The model did not return structured data (it may have refused)")
        return StructuredResult(parsed=response.output_parsed, usage=_usage(model, response.usage))

    async def embed(self, texts: list[str], *, is_query: bool = False) -> EmbeddingResult:
        try:
            response = await self._client.embeddings.create(
                model=self._embedding_model, input=texts, dimensions=self._dimensions
            )
        except Exception as exc:
            raise _translate(exc) from None
        vectors = [item.embedding for item in sorted(response.data, key=lambda d: d.index)]
        tokens = int(getattr(response.usage, "prompt_tokens", 0) or 0)
        return EmbeddingResult(
            vectors=vectors, usage=Usage(model=self._embedding_model, input_tokens=tokens)
        )

    async def respond(
        self,
        *,
        instructions: str,
        items: list[dict[str, Any]],
        tools: list[ToolSpec] | None = None,
        model: str | None = None,
    ) -> ModelTurn:
        model = model or self._chat_model
        kwargs: dict[str, Any] = {}
        if tools:
            kwargs["tools"] = [
                {
                    "type": "function",
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                    "strict": False,  # arguments are validated by us against the same schema
                }
                for t in tools
            ]
        try:
            response = await self._client.responses.create(
                model=model, instructions=instructions, input=items, store=False, **kwargs
            )
        except Exception as exc:
            raise _translate(exc) from None
        calls = [
            ToolCall(call_id=o.call_id, name=o.name, arguments=o.arguments)
            for o in response.output
            if getattr(o, "type", None) == "function_call"
        ]
        return ModelTurn(
            text=response.output_text or None,
            tool_calls=calls,
            usage=_usage(model, response.usage),
        )
