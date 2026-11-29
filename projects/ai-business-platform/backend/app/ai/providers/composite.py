from typing import Any

from app.ai.providers.base import AIProvider, EmbeddingResult, ImageInput, ModelTurn, StructuredResult, T, ToolSpec


class CompositeProvider:
    """Chat/extraction from one provider, embeddings from another.

    Needed because some vendors (Anthropic) have no embedding API. The two halves are billed and
    rate limited independently.
    """

    def __init__(self, chat: AIProvider, embedder: AIProvider) -> None:
        self._chat = chat
        self._embedder = embedder
        self.name = f"{chat.name}+{embedder.name}"

    async def aclose(self) -> None:
        for part in (self._chat, self._embedder):
            closer = getattr(part, "aclose", None)
            if closer is not None:
                await closer()

    async def extract_structured(
        self, *, schema: type[T], instructions: str, text: str | None, images: list[ImageInput], model: str | None = None
    ) -> StructuredResult[T]:
        return await self._chat.extract_structured(schema=schema, instructions=instructions, text=text, images=images, model=model)

    async def embed(self, texts: list[str], *, is_query: bool = False) -> EmbeddingResult:
        return await self._embedder.embed(texts, is_query=is_query)

    async def respond(
        self, *, instructions: str, items: list[dict[str, Any]], tools: list[ToolSpec] | None = None, model: str | None = None
    ) -> ModelTurn:
        return await self._chat.respond(instructions=instructions, items=items, tools=tools, model=model)
