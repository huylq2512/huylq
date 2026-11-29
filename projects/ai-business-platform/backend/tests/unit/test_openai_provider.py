"""The OpenAI adapter with the SDK client replaced by a stub (no network, no API key).

These tests check OUR code: request construction, response parsing and error translation.
They cannot prove the real service accepts the request: that needs a live key.
"""

from types import SimpleNamespace

import httpx
import openai
import pytest

from app.ai.extraction.schemas import InvoiceExtraction
from app.ai.providers.base import (
    AIBadOutput,
    AIProviderError,
    AIProviderTimeout,
    AIProviderUnavailable,
    AIRateLimited,
    ImageInput,
    ToolSpec,
)
from app.ai.providers.openai_provider import OpenAIProvider, _translate
from tests.helpers import make_invoice

REQUEST = httpx.Request("POST", "https://api.openai.com/v1/responses")


def provider() -> OpenAIProvider:
    return OpenAIProvider("sk-test", extraction_model="m-extract", chat_model="m-chat", embedding_model="m-embed",
                          embedding_dimensions=1536, timeout=5, max_retries=0)  # fmt: skip


class Recorder:
    def __init__(self, result=None, error=None):
        self.result, self.error, self.kwargs = result, error, None

    async def _call(self, **kwargs):
        self.kwargs = kwargs
        if self.error:
            raise self.error
        return self.result

    parse = create = _call


def install(p: OpenAIProvider, *, responses=None, embeddings=None):
    p._client = SimpleNamespace(responses=responses, embeddings=embeddings)  # type: ignore[assignment]


async def test_structured_extraction_builds_the_request_and_parses_the_answer():
    p = provider()
    parsed = make_invoice()
    rec = Recorder(SimpleNamespace(output_parsed=parsed, usage=SimpleNamespace(input_tokens=120, output_tokens=40)))
    install(p, responses=rec)

    result = await p.extract_structured(
        schema=InvoiceExtraction, instructions="rules", text="Invoice text", images=[ImageInput(b"\x89PNGdata", "image/png")]
    )

    assert result.parsed is parsed and (result.usage.model, result.usage.input_tokens, result.usage.output_tokens) == ("m-extract", 120, 40)
    kw = rec.kwargs
    assert kw["model"] == "m-extract" and kw["instructions"] == "rules" and kw["text_format"] is InvoiceExtraction
    assert kw["store"] is False and kw["temperature"] == 0  # documents are not retained at the provider
    content = kw["input"][0]["content"]
    assert content[0] == {"type": "input_text", "text": "Invoice text"}
    assert content[1]["type"] == "input_image" and content[1]["image_url"].startswith("data:image/png;base64,")


async def test_a_refusal_or_empty_parse_is_bad_output():
    p = provider()
    install(p, responses=Recorder(SimpleNamespace(output_parsed=None, usage=None)))

    with pytest.raises(AIBadOutput):
        await p.extract_structured(schema=InvoiceExtraction, instructions="x", text="t", images=[])


async def test_nothing_to_extract_is_rejected_before_calling_the_api():
    p = provider()
    rec = Recorder()
    install(p, responses=rec)

    with pytest.raises(AIBadOutput):
        await p.extract_structured(schema=InvoiceExtraction, instructions="x", text=None, images=[])
    assert rec.kwargs is None


async def test_embeddings_are_returned_in_input_order_with_usage():
    p = provider()
    data = [SimpleNamespace(index=1, embedding=[0.2]), SimpleNamespace(index=0, embedding=[0.1])]  # out of order
    rec = Recorder(SimpleNamespace(data=data, usage=SimpleNamespace(prompt_tokens=7)))
    install(p, embeddings=rec)

    result = await p.embed(["a", "b"])

    assert result.vectors == [[0.1], [0.2]] and result.usage.input_tokens == 7 and result.usage.model == "m-embed"
    assert rec.kwargs == {"model": "m-embed", "input": ["a", "b"], "dimensions": 1536}


async def test_function_calls_and_text_are_parsed_from_the_response():
    p = provider()
    output = [
        SimpleNamespace(type="message"),
        SimpleNamespace(type="function_call", call_id="call_1", name="search_customers", arguments='{"query": "ABC"}'),
    ]
    rec = Recorder(SimpleNamespace(output=output, output_text="", usage=SimpleNamespace(input_tokens=9, output_tokens=3)))
    install(p, responses=rec)

    turn = await p.respond(instructions="sys", items=[{"role": "user", "content": "hi"}],
                           tools=[ToolSpec("search_customers", "find", {"type": "object", "properties": {}})])  # fmt: skip

    assert turn.text is None and [(c.call_id, c.name, c.arguments) for c in turn.tool_calls] == [("call_1", "search_customers", '{"query": "ABC"}')]
    tool = rec.kwargs["tools"][0]
    assert tool["type"] == "function" and tool["name"] == "search_customers" and rec.kwargs["store"] is False
    assert rec.kwargs["input"] == [{"role": "user", "content": "hi"}]


async def test_plain_answers_have_text_and_no_calls():
    p = provider()
    install(p, responses=Recorder(SimpleNamespace(output=[], output_text="Hello", usage=None)))

    turn = await p.respond(instructions="s", items=[{"role": "user", "content": "hi"}])

    assert turn.text == "Hello" and turn.tool_calls == []


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (openai.APITimeoutError(request=REQUEST), AIProviderTimeout),
        (openai.APIConnectionError(request=REQUEST), AIProviderUnavailable),
        (openai.RateLimitError("slow down", response=httpx.Response(429, request=REQUEST), body=None), AIRateLimited),
        (openai.AuthenticationError("bad key sk-secret", response=httpx.Response(401, request=REQUEST), body=None), AIProviderUnavailable),
        (openai.InternalServerError("boom", response=httpx.Response(500, request=REQUEST), body=None), AIProviderError),
    ],
)
async def test_sdk_errors_become_typed_errors_without_leaking_details(error, expected):
    p = provider()
    install(p, responses=Recorder(error=error))

    with pytest.raises(expected) as info:
        await p.respond(instructions="s", items=[{"role": "user", "content": "hi"}])

    assert "sk-secret" not in str(info.value) and "boom" not in info.value.message


def test_unknown_exceptions_pass_through_untouched():
    error = ValueError("not an SDK error")
    assert _translate(error) is error
