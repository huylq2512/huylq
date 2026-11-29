"""The Gemini adapter with the SDK client stubbed (no network, no key).

Verifies OUR code: conversion of conversation items, request settings, response parsing and error
translation. (A live run against the real service was done separately; see docs/05.)
"""

import base64
from types import SimpleNamespace

import httpx
import pytest
from google.genai import errors as genai_errors
from google.genai import types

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
from app.ai.providers.gemini_provider import GeminiProvider, _translate, to_contents
from tests.helpers import make_invoice


def provider() -> GeminiProvider:
    return GeminiProvider("AIza-test", model="m-chat", embedding_model="m-embed", embedding_dimensions=4, timeout=5, max_retries=0)


class Models:
    def __init__(self, result=None, error=None):
        self.result, self.error, self.calls = result, error, []

    async def generate_content(self, *, model, contents, config):
        self.calls.append({"model": model, "contents": contents, "config": config})
        if self.error:
            raise self.error
        return self.result

    embed_content = generate_content


def install(p: GeminiProvider, models: Models) -> None:
    p._client = SimpleNamespace(aio=SimpleNamespace(models=models))  # type: ignore[assignment]


def usage(prompt=10, out=5, thoughts=0):
    return SimpleNamespace(prompt_token_count=prompt, candidates_token_count=out, thoughts_token_count=thoughts)


# --- conversion ---------------------------------------------------------------------------


def test_items_become_alternating_gemini_contents_with_tool_exchange():
    signature = base64.b64encode(b"sig-bytes").decode()
    items = [
        {"role": "user", "content": "find ABC"},
        {"type": "function_call", "call_id": "c1", "name": "search_customers", "arguments": '{"query": "ABC"}', "thought_signature": signature},
        {"type": "function_call_output", "call_id": "c1", "output": '[{"id": 7}]'},
        {"role": "assistant", "content": "Found it"},
        {"role": "user", "content": "thanks"},
    ]

    contents = to_contents(items)

    assert [c.role for c in contents] == ["user", "model", "user", "model", "user"]
    call = contents[1].parts[0]
    assert call.function_call.name == "search_customers" and dict(call.function_call.args) == {"query": "ABC"}
    assert call.thought_signature == b"sig-bytes"  # echoed back, as Gemini 3 requires
    response = contents[2].parts[0].function_response
    assert response.name == "search_customers" and response.response == {"output": [{"id": 7}]}
    assert contents[3].parts[0].text == "Found it"


def test_a_batch_of_parallel_calls_stays_one_model_turn_with_only_the_first_signature():
    """Regression: Gemini issues one signature per batch; splitting the batch made it reject the call."""
    sig = base64.b64encode(b"first-only").decode()
    items = [
        {"role": "user", "content": "check stock of three desks"},
        {"type": "function_call", "call_id": "a", "name": "check_stock", "arguments": '{"product_id": 1}', "thought_signature": sig},
        {"type": "function_call", "call_id": "b", "name": "check_stock", "arguments": '{"product_id": 2}'},
        {"type": "function_call", "call_id": "c", "name": "check_stock", "arguments": '{"product_id": 3}'},
        {"type": "function_call_output", "call_id": "a", "output": '{"free": 1}'},
        {"type": "function_call_output", "call_id": "b", "output": '{"free": 2}'},
        {"type": "function_call_output", "call_id": "c", "output": '{"free": 3}'},
    ]

    contents = to_contents(items)

    assert [c.role for c in contents] == ["user", "model", "user"]
    calls = contents[1].parts
    assert [p.function_call.args["product_id"] for p in calls] == [1, 2, 3]
    assert calls[0].thought_signature == b"first-only" and calls[1].thought_signature is None
    assert [p.function_response.response["free"] for p in contents[2].parts] == [1, 2, 3]


def test_parallel_calls_and_plain_text_outputs_are_merged_and_wrapped():
    items = [
        {"role": "user", "content": "x"},
        {"type": "function_call", "call_id": "a", "name": "t1", "arguments": "{}"},
        {"type": "function_call", "call_id": "b", "name": "t2", "arguments": "not json"},
        {"type": "function_call_output", "call_id": "a", "output": '{"ok": true}'},
        {"type": "function_call_output", "call_id": "b", "output": "plain text"},
    ]

    contents = to_contents(items)

    assert [c.role for c in contents] == ["user", "model", "user"]
    assert len(contents[1].parts) == 2 and len(contents[2].parts) == 2  # merged per role
    assert dict(contents[1].parts[1].function_call.args) == {}  # unparsable arguments become empty
    assert contents[2].parts[0].function_response.response == {"ok": True}
    assert contents[2].parts[1].function_response.response == {"output": "plain text"}


# --- calls --------------------------------------------------------------------------------


async def test_extraction_request_and_parsed_result():
    p, parsed = provider(), make_invoice()
    models = Models(SimpleNamespace(parsed=parsed, text=None, usage_metadata=usage(100, 40, 5)))
    install(p, models)

    result = await p.extract_structured(schema=InvoiceExtraction, instructions="rules", text="doc", images=[ImageInput(b"\x89PNG", "image/png")])

    assert result.parsed is parsed and (result.usage.input_tokens, result.usage.output_tokens) == (100, 45)  # thoughts count as output
    call = models.calls[0]
    assert call["model"] == "m-chat" and call["config"].system_instruction == "rules"
    assert call["config"].response_mime_type == "application/json" and call["config"].response_schema is InvoiceExtraction
    assert call["config"].thinking_config.thinking_budget == 0 and call["config"].temperature == 0
    parts = call["contents"][0].parts
    assert parts[0].text == "doc" and parts[1].inline_data.mime_type == "image/png"


async def test_extraction_falls_back_to_raw_json_and_rejects_garbage():
    p = provider()
    install(p, Models(SimpleNamespace(parsed=None, text=make_invoice().model_dump_json(), usage_metadata=None)))
    assert (await p.extract_structured(schema=InvoiceExtraction, instructions="x", text="t", images=[])).parsed.invoice_number.value == "INV-001"

    install(p, Models(SimpleNamespace(parsed=None, text="not json", usage_metadata=None)))
    with pytest.raises(AIBadOutput):
        await p.extract_structured(schema=InvoiceExtraction, instructions="x", text="t", images=[])


async def test_nothing_to_extract_never_reaches_the_api():
    p, models = provider(), Models()
    install(p, models)

    with pytest.raises(AIBadOutput):
        await p.extract_structured(schema=InvoiceExtraction, instructions="x", text=None, images=[])
    assert models.calls == []


async def test_embeddings_use_task_types_resize_and_normalise():
    p = provider()
    models = Models(SimpleNamespace(embeddings=[SimpleNamespace(values=[3.0, 4.0, 0.0, 0.0]), SimpleNamespace(values=[0.0, 0.0, 0.0, 2.0])]))
    install(p, models)

    doc = await p.embed(["a", "b"])
    query_models = Models(SimpleNamespace(embeddings=[SimpleNamespace(values=[1.0, 0.0, 0.0, 0.0])]))
    install(p, query_models)
    await p.embed(["q"], is_query=True)

    assert doc.vectors == [[0.6, 0.8, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0]]  # unit length
    assert models.calls[0]["config"].output_dimensionality == 4 and models.calls[0]["config"].task_type == "RETRIEVAL_DOCUMENT"
    assert query_models.calls[0]["config"].task_type == "RETRIEVAL_QUERY"


async def test_embedding_count_mismatch_is_bad_output():
    p = provider()
    install(p, Models(SimpleNamespace(embeddings=[SimpleNamespace(values=[1.0])])))

    with pytest.raises(AIBadOutput):
        await p.embed(["a", "b"])


async def test_respond_parses_text_calls_and_signatures_and_disables_auto_calling():
    p = provider()
    part_call = SimpleNamespace(function_call=SimpleNamespace(id=None, name="check_stock", args={"product_id": 5}), thought_signature=b"sig", text=None, thought=False)
    part_text = SimpleNamespace(function_call=None, thought_signature=None, text="Checking", thought=False)
    part_thought = SimpleNamespace(function_call=None, thought_signature=None, text="hidden reasoning", thought=True)
    response = SimpleNamespace(candidates=[SimpleNamespace(content=SimpleNamespace(parts=[part_thought, part_text, part_call]))], usage_metadata=usage())
    models = Models(response)
    install(p, models)

    turn = await p.respond(instructions="sys", items=[{"role": "user", "content": "hi"}],
                           tools=[ToolSpec("check_stock", "stock", {"type": "object", "properties": {"product_id": {"type": "integer"}}})])  # fmt: skip

    assert turn.text == "Checking" and "hidden reasoning" not in turn.text
    (call,) = turn.tool_calls
    assert call.name == "check_stock" and call.arguments == '{"product_id": 5}' and call.call_id.startswith("call_")
    assert call.extra == {"thought_signature": base64.b64encode(b"sig").decode()}
    config = models.calls[0]["config"]
    assert config.automatic_function_calling.disable is True  # we execute tools ourselves
    declaration = config.tools[0].function_declarations[0]
    assert declaration.name == "check_stock" and declaration.parameters_json_schema["type"] == "object"


async def test_respond_handles_empty_candidates():
    p = provider()
    install(p, Models(SimpleNamespace(candidates=[], usage_metadata=None)))

    turn = await p.respond(instructions="s", items=[{"role": "user", "content": "hi"}])

    assert turn.text is None and turn.tool_calls == []


# --- errors -------------------------------------------------------------------------------


def api_error(code: int) -> genai_errors.APIError:
    cls = genai_errors.ClientError if code < 500 else genai_errors.ServerError
    return cls(code, {"error": {"code": code, "message": f"detail with key AIza-secret {code}", "status": "X"}})


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (httpx.ReadTimeout("slow"), AIProviderTimeout),
        (httpx.ConnectError("refused"), AIProviderUnavailable),
        (api_error(429), AIRateLimited),
        (api_error(401), AIProviderNotConfigured),
        (api_error(403), AIProviderNotConfigured),
        (api_error(503), AIProviderUnavailable),
        (api_error(504), AIProviderTimeout),
        (api_error(400), AIProviderError),
        (api_error(404), AIProviderError),
    ],
)
async def test_errors_are_translated_and_never_leak_details(error, expected):
    p = provider()
    install(p, Models(error=error))

    with pytest.raises(expected) as info:
        await p.respond(instructions="s", items=[{"role": "user", "content": "hi"}])

    assert "AIza-secret" not in str(info.value) and "detail" not in info.value.message


def test_unknown_exceptions_pass_through():
    error = ValueError("bug")
    assert _translate(error) is error


def test_response_schema_is_accepted_by_the_sdk():
    # the schema we send must at least be buildable into the SDK's own types
    types.GenerateContentConfig(response_mime_type="application/json", response_schema=InvoiceExtraction)
