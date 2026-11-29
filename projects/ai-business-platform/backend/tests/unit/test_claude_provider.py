"""The Claude adapter, the embedding split and the factory, with the SDK client stubbed.

Verifies OUR code: message conversion, forced-tool structured extraction, parsing, error
translation and provider selection. It cannot prove the live service accepts the requests (the
key supplied so far was rejected by Anthropic, so no live run exists yet).
"""

from types import SimpleNamespace

import anthropic
import httpx
import pytest

from app.ai.extraction.schemas import InvoiceExtraction
from app.ai.providers.base import (
    AIBadOutput,
    AIProviderError,
    AIProviderNotConfigured,
    AIProviderTimeout,
    AIProviderUnavailable,
    AIRateLimited,
    ImageInput,
    ToolSpec,
)
from app.ai.providers.claude_provider import ClaudeProvider, _translate, to_messages
from app.ai.providers.composite import CompositeProvider
from app.ai.providers.factory import UnavailableProvider, build_provider
from app.ai.providers.fake import FakeProvider
from app.config import Settings
from tests.helpers import make_invoice

REQUEST = httpx.Request("POST", "https://api.anthropic.com/v1/messages")


def provider(**kw) -> ClaudeProvider:
    return ClaudeProvider("sk-ant-test", model="m-chat", extraction_model="m-extract", timeout=5, max_retries=0, **kw)


class Messages:
    def __init__(self, result=None, error=None):
        self.result, self.error, self.calls = result, error, []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return self.result


def install(p: ClaudeProvider, messages: Messages) -> None:
    p._client = SimpleNamespace(messages=messages)  # type: ignore[assignment]


def block(type_, **kw):
    return SimpleNamespace(type=type_, **kw)


def response(content, usage=(10, 5), stop="end_turn"):
    return SimpleNamespace(content=content, usage=SimpleNamespace(input_tokens=usage[0], output_tokens=usage[1]), stop_reason=stop)


# --- conversion ---------------------------------------------------------------------------


def test_items_become_anthropic_messages_with_batched_tool_use_and_results():
    items = [
        {"role": "user", "content": "check three desks"},
        {"type": "function_call", "call_id": "toolu_1", "name": "check_stock", "arguments": '{"product_id": 1}'},
        {"type": "function_call", "call_id": "toolu_2", "name": "check_stock", "arguments": '{"product_id": 2}'},
        {"type": "function_call_output", "call_id": "toolu_1", "output": '{"free": 1}'},
        {"type": "function_call_output", "call_id": "toolu_2", "output": '{"free": 2}'},
        {"role": "assistant", "content": "Done"},
        {"role": "user", "content": "thanks"},
    ]

    messages = to_messages(items)

    assert [m["role"] for m in messages] == ["user", "assistant", "user", "assistant", "user"]
    uses = messages[1]["content"]
    assert [(b["type"], b["id"], b["input"]) for b in uses] == [("tool_use", "toolu_1", {"product_id": 1}), ("tool_use", "toolu_2", {"product_id": 2})]
    results = messages[2]["content"]  # both results in the single user turn right after the calls
    assert [(b["type"], b["tool_use_id"], b["content"]) for b in results] == [("tool_result", "toolu_1", '{"free": 1}'), ("tool_result", "toolu_2", '{"free": 2}')]
    assert messages[3]["content"][0] == {"type": "text", "text": "Done"}


def test_unparsable_arguments_become_an_empty_input():
    messages = to_messages([{"role": "user", "content": "x"}, {"type": "function_call", "call_id": "a", "name": "t", "arguments": "not json"}])
    assert messages[1]["content"][0]["input"] == {}


# --- calls --------------------------------------------------------------------------------


async def test_extraction_forces_the_schema_tool_and_validates_the_result():
    p, parsed = provider(base_url="https://gateway.example/v1"), make_invoice()
    messages = Messages(response([block("tool_use", id="t1", name="record_extraction", input=parsed.model_dump(mode="json"))], usage=(120, 40)))
    install(p, messages)

    result = await p.extract_structured(schema=InvoiceExtraction, instructions="rules", text="doc text", images=[ImageInput(b"\x89PNG", "image/png")])

    assert result.parsed == parsed and (result.usage.model, result.usage.input_tokens, result.usage.output_tokens) == ("m-extract", 120, 40)
    call = messages.calls[0]
    assert call["model"] == "m-extract" and call["system"] == "rules"
    assert call["tool_choice"] == {"type": "tool", "name": "record_extraction"}
    assert call["tools"][0]["input_schema"]["type"] == "object" and "invoice_number" in call["tools"][0]["input_schema"]["properties"]
    content = call["messages"][0]["content"]
    assert content[0]["type"] == "image" and content[0]["source"]["media_type"] == "image/png" and content[1] == {"type": "text", "text": "doc text"}


@pytest.mark.parametrize(
    "result",
    [
        response([block("text", text="I refuse")]),  # no tool call
        response([block("tool_use", id="t", name="record_extraction", input={"invoice_number": "x"})]),  # wrong shape
        response([block("tool_use", id="t", name="record_extraction", input={})], stop="max_tokens"),  # truncated
    ],
)
async def test_unusable_extraction_output_is_bad_output(result):
    p = provider()
    install(p, Messages(result))

    with pytest.raises(AIBadOutput):
        await p.extract_structured(schema=InvoiceExtraction, instructions="x", text="t", images=[])


async def test_nothing_to_extract_never_reaches_the_api():
    p, messages = provider(), Messages()
    install(p, messages)

    with pytest.raises(AIBadOutput):
        await p.extract_structured(schema=InvoiceExtraction, instructions="x", text=None, images=[])
    assert messages.calls == []


async def test_respond_parses_text_and_parallel_tool_calls():
    p = provider()
    messages = Messages(response([block("text", text="Checking"), block("tool_use", id="toolu_9", name="check_stock", input={"product_id": 5})], usage=(30, 8)))
    install(p, messages)

    turn = await p.respond(instructions="sys", items=[{"role": "user", "content": "hi"}],
                           tools=[ToolSpec("check_stock", "stock", {"type": "object", "properties": {"product_id": {"type": "integer"}}})])  # fmt: skip

    assert turn.text == "Checking" and [(c.call_id, c.name, c.arguments) for c in turn.tool_calls] == [("toolu_9", "check_stock", '{"product_id": 5}')]
    assert (turn.usage.model, turn.usage.input_tokens) == ("m-chat", 30)
    kw = messages.calls[0]
    assert kw["system"] == "sys" and kw["tools"][0] == {"name": "check_stock", "description": "stock", "input_schema": {"type": "object", "properties": {"product_id": {"type": "integer"}}}}


async def test_claude_has_no_embeddings():
    with pytest.raises(AIProviderNotConfigured):
        await provider().embed(["x"])


# --- errors -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (anthropic.APITimeoutError(request=REQUEST), AIProviderTimeout),
        (anthropic.APIConnectionError(request=REQUEST), AIProviderUnavailable),
        (anthropic.RateLimitError("slow", response=httpx.Response(429, request=REQUEST), body=None), AIRateLimited),
        (anthropic.AuthenticationError("bad key sk-ant-secret", response=httpx.Response(401, request=REQUEST), body=None), AIProviderNotConfigured),
        (anthropic.InternalServerError("boom", response=httpx.Response(500, request=REQUEST), body=None), AIProviderUnavailable),
        (anthropic.BadRequestError("bad request detail", response=httpx.Response(400, request=REQUEST), body=None), AIProviderError),
    ],
)
async def test_sdk_errors_are_translated_without_leaking_details(error, expected):
    p = provider()
    install(p, Messages(error=error))

    with pytest.raises(expected) as info:
        await p.respond(instructions="s", items=[{"role": "user", "content": "hi"}])

    assert "sk-ant-secret" not in str(info.value) and "detail" not in info.value.message and "boom" not in info.value.message


def test_unknown_exceptions_pass_through():
    error = ValueError("bug")
    assert _translate(error) is error


def test_base_url_is_passed_to_the_sdk():
    p = provider(base_url="https://gateway.example/v1")
    assert str(p._client.base_url).startswith("https://gateway.example/v1")


# --- composite and factory ------------------------------------------------------------------


async def test_composite_sends_chat_to_one_provider_and_embeddings_to_the_other():
    chat, embedder = FakeProvider(), FakeProvider(8)
    composite = CompositeProvider(chat, embedder)  # type: ignore[arg-type]
    chat.turn_queue.append(SimpleNamespace(text="hi", tool_calls=[], usage=None))

    await composite.respond(instructions="s", items=[{"role": "user", "content": "x"}])
    vectors = await composite.embed(["a", "b"], is_query=True)

    assert [c["kind"] for c in chat.calls] == ["respond"] and [c["kind"] for c in embedder.calls] == ["embed"]
    assert len(vectors.vectors[0]) == 8 and composite.name == "fake+fake"


def settings(**kw) -> Settings:
    base = dict(database_url="postgresql+asyncpg://u:p@h/d", redis_url="redis://h", secret_key="x" * 40)
    return Settings(_env_file=None, **{**base, **kw})  # type: ignore[call-arg]


def test_factory_builds_claude_with_gemini_embeddings_when_both_keys_exist():
    s = settings(ai_provider="claude", anthropic_api_key="sk-ant-x", gemini_api_key="AIza-x", anthropic_base_url="https://gw.example/v1")

    p = build_provider(s)

    assert isinstance(p, CompositeProvider) and p.name == "claude+gemini"
    assert s.embedding_provider_name == "gemini" and s.active_embedding_model == "gemini-embedding-001"


def test_factory_falls_back_to_openai_embeddings_and_reports_when_none_exist():
    with_openai = settings(ai_provider="claude", anthropic_api_key="k", openai_api_key="sk-x")
    nothing = settings(ai_provider="claude", anthropic_api_key="k")

    assert build_provider(with_openai).name == "claude+openai" and with_openai.active_embedding_model == "text-embedding-3-small"
    assert nothing.embedding_provider_name == "none" and build_provider(nothing).name == "claude+none"


async def test_without_an_embedding_provider_only_search_is_disabled():
    p = build_provider(settings(ai_provider="claude", anthropic_api_key="k"))

    with pytest.raises(AIProviderNotConfigured, match="embedding"):
        await p.embed(["x"])


def test_claude_without_a_key_is_unavailable_not_a_crash():
    p = build_provider(settings(ai_provider="claude"))

    assert isinstance(p, UnavailableProvider) and p.name == "none"


def test_explicit_embedding_provider_overrides_auto():
    s = settings(ai_provider="claude", anthropic_api_key="k", gemini_api_key="AIza", openai_api_key="sk", ai_embedding_provider="openai")
    assert s.embedding_provider_name == "openai"
