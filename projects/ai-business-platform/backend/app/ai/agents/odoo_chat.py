"""Stateless model turns for Discuss; business tools execute inside Odoo as the sender."""

import asyncio
import json
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from app.ai.agents.prompts import AGENT_INSTRUCTIONS
from app.ai.providers.base import AIBadOutput, AIProvider, AIProviderTimeout, ToolSpec
from app.ai.tools.definitions import build_registry

READ_TOOLS = frozenset({
    "search_products", "get_product_price", "check_stock", "search_customers",
    "get_customer", "search_orders", "get_order",
})
# Stay below the addon's 30-second HTTP read timeout, including SDK retries.
TURN_TIMEOUT_SECONDS = 25
DISCUSS_INSTRUCTIONS = AGENT_INSTRUCTIONS + """

You are Odoo AI, the user's private assistant inside Odoo Discuss.
This chat supports READ-ONLY tools only. You cannot create/update quotations or any records.
If asked to change data, explain that this chat currently only supports lookups. Do not claim a change.
Always query tools before answering questions about actual products, availability, prices or orders.
For product searches, use short keywords; if the user gives Vietnamese words but results are empty,
try an English equivalent once (e.g. ghế -> Chair), and explain which matches you found.
Answer in Vietnamese unless the user asks otherwise. Distinguish list price from customer-specific price.
"""


class DiscussItem(BaseModel):
    role: Literal["user", "assistant"] | None = None
    content: str | None = Field(default=None, max_length=12_000)
    type: Literal["function_call", "function_call_output"] | None = None
    call_id: str | None = Field(default=None, max_length=200)
    name: str | None = Field(default=None, max_length=100)
    arguments: str | None = Field(default=None, max_length=4000)
    output: str | None = Field(default=None, max_length=12_000)
    thought_signature: str | None = Field(default=None, max_length=20_000)

    model_config = {"extra": "forbid"}

    @model_validator(mode="after")
    def validate_shape(self):
        if self.type:
            if self.role is not None or not self.call_id:
                raise ValueError("Tool items need a call_id and no role")
            if self.type == "function_call" and (self.name not in READ_TOOLS or self.arguments is None):
                raise ValueError("Only supported read-only tool calls are accepted")
            if self.type == "function_call_output" and self.output is None:
                raise ValueError("Tool output is required")
        elif self.role is None or not self.content:
            raise ValueError("A user/assistant message needs content")
        return self


class DiscussTurnRequest(BaseModel):
    items: list[DiscussItem] = Field(min_length=1, max_length=80)


async def discuss_turn(provider: AIProvider, items: list[DiscussItem]) -> tuple[dict[str, Any], Any]:
    registry = build_registry()
    tools = [
        ToolSpec(name=t.name, description=t.description, parameters=t.params.model_json_schema())
        for t in registry.tools.values() if t.name in READ_TOOLS and not t.sensitive
    ]
    try:
        async with asyncio.timeout(TURN_TIMEOUT_SECONDS):
            turn = await provider.respond(
                instructions=DISCUSS_INSTRUCTIONS,
                items=[item.model_dump(exclude_none=True) for item in items], tools=tools,
            )
    except TimeoutError:
        raise AIProviderTimeout("The AI provider did not answer in time") from None
    if len(turn.tool_calls) > 5:
        raise AIBadOutput("The assistant requested too many tools at once")
    calls = []
    for call in turn.tool_calls:
        tool = registry.get(call.name)
        if call.name not in READ_TOOLS or tool is None or tool.sensitive:
            raise AIBadOutput("The assistant requested a tool unavailable in Discuss")
        try:
            params = tool.params.model_validate_json(call.arguments or "{}")
        except ValueError:
            raise AIBadOutput("The assistant returned invalid tool arguments") from None
        calls.append({
            "call_id": call.call_id, "name": call.name,
            "arguments": json.dumps(params.model_dump(mode="json"), ensure_ascii=False),
            "extra": {k: v for k, v in call.extra.items() if k == "thought_signature"},
        })
    return {"reply": (turn.text or "")[:12_000], "tool_calls": calls}, turn.usage
