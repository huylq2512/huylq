"""Deterministic offline provider for tests and local demos (AI_PROVIDER=fake).

- `embed` hashes tokens into a fixed-size vector, so texts sharing words get high cosine
  similarity: enough to test retrieval and ranking without any network.
- `extract_structured` returns whatever the test queued (or a schema-valid "all missing" object).
- `respond` replays a scripted list of turns, so agent loops can be tested step by step.
"""

import hashlib
import math
import re
from collections import deque
from typing import Any

from app.ai.providers.base import (
    EmbeddingResult,
    ImageInput,
    ModelTurn,
    StructuredResult,
    T,
    ToolSpec,
    Usage,
)

_TOKEN = re.compile(r"\w+", re.UNICODE)


def hash_embedding(text: str, dimensions: int) -> list[float]:
    vector = [0.0] * dimensions
    for token in _TOKEN.findall(text.lower()):
        digest = hashlib.blake2b(token.encode(), digest_size=8).digest()
        vector[int.from_bytes(digest, "big") % dimensions] += 1.0
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


def _demo_invoice(schema: type[T]) -> T:
    """A consistent sample invoice (2 x 50 + 10 tax = 110), clearly marked as demo data."""

    def text(v: str | None):
        return {"value": v, "status": "extracted" if v else "missing", "confidence": 0.9 if v else None, "note": "demo data" if v else None}

    def num(v: float | None):
        return {"value": v, "status": "extracted" if v is not None else "missing", "confidence": 0.9 if v is not None else None, "note": None}

    return schema.model_validate({
        "invoice_number": text("DEMO-0001"), "invoice_date": text("2026-11-01"), "due_date": text("2026-12-01"),
        "currency": text("USD"), "vendor_name": text("Demo Vendor Ltd"), "vendor_tax_code": text(None),
        "customer_name": text(None), "customer_tax_code": text(None),
        "subtotal": num(100.0), "tax_amount": num(10.0), "total_amount": num(110.0),
        "lines": [{"description": text("Demo item"), "product_code": text(None), "quantity": num(2.0),
                   "unit_price": num(50.0), "tax_rate": num(10.0), "line_total": num(100.0)}],
    })  # fmt: skip


class FakeProvider:
    name = "fake"

    def __init__(self, embedding_dimensions: int = 1536, demo: bool = False) -> None:
        self.dimensions = embedding_dimensions
        self.demo = demo  # AI_PROVIDER=fake: answer extractions with a canned invoice (demos only)
        self.structured_queue: deque[Any] = deque()  # parsed objects or exceptions
        self.turn_queue: deque[ModelTurn | Exception] = deque()
        self.calls: list[dict[str, Any]] = []  # everything the provider was asked, for assertions

    async def extract_structured(
        self,
        *,
        schema: type[T],
        instructions: str,
        text: str | None,
        images: list[ImageInput],
        model: str | None = None,
    ) -> StructuredResult[T]:
        self.calls.append(
            {"kind": "extract", "instructions": instructions, "text": text, "images": len(images)}
        )
        if not self.structured_queue:
            if self.demo:
                return StructuredResult(parsed=_demo_invoice(schema), usage=Usage(model="fake", input_tokens=10, output_tokens=5))
            raise AssertionError("FakeProvider: no structured result queued")
        item = self.structured_queue.popleft()
        if isinstance(item, Exception):
            raise item
        return StructuredResult(parsed=item, usage=Usage(model="fake", input_tokens=10, output_tokens=5))

    async def embed(self, texts: list[str], *, is_query: bool = False) -> EmbeddingResult:
        self.calls.append({"kind": "embed", "count": len(texts)})
        return EmbeddingResult(
            vectors=[hash_embedding(t, self.dimensions) for t in texts],
            usage=Usage(model="fake-embedding", input_tokens=sum(len(t.split()) for t in texts)),
        )

    async def respond(
        self,
        *,
        instructions: str,
        items: list[dict[str, Any]],
        tools: list[ToolSpec] | None = None,
        model: str | None = None,
    ) -> ModelTurn:
        self.calls.append(
            {"kind": "respond", "instructions": instructions, "items": list(items),
             "tools": [t.name for t in tools or []]}  # fmt: skip
        )
        if not self.turn_queue:
            raise AssertionError("FakeProvider: no turn queued")
        turn = self.turn_queue.popleft()
        if isinstance(turn, Exception):
            raise turn
        return turn
