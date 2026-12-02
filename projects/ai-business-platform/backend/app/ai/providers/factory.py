from app.ai.providers.base import AIProvider, AIProviderNotConfigured
from app.ai.providers.claude_provider import ClaudeProvider
from app.ai.providers.composite import CompositeProvider
from app.ai.providers.fake import FakeProvider
from app.ai.providers.gemini_provider import GeminiProvider
from app.ai.providers.openai_provider import OpenAIProvider
from app.config import Settings


class UnavailableProvider:
    """Stands in when no provider is configured: AI endpoints answer 503, the rest still works."""

    name = "none"

    def __init__(self, reason: str) -> None:
        self._reason = reason

    async def _fail(self, *_: object, **__: object) -> None:
        raise AIProviderNotConfigured(self._reason)

    extract_structured = embed = respond = _fail  # type: ignore[assignment]


def _unavailable(reason: str) -> AIProvider:
    return UnavailableProvider(reason)  # type: ignore[return-value]


def _gemini(settings: Settings) -> AIProvider:
    if not settings.gemini_api_key:
        return _unavailable("AI is not configured (GEMINI_API_KEY is not set)")
    return GeminiProvider(  # type: ignore[return-value]
        settings.gemini_api_key,
        model=settings.gemini_model,
        embedding_model=settings.gemini_embedding_model,
        embedding_dimensions=settings.ai_embedding_dimensions,
        timeout=settings.ai_timeout_seconds,
        max_retries=settings.ai_max_retries,
    )


def _openai(settings: Settings) -> AIProvider:
    if not settings.openai_api_key:
        return _unavailable("AI is not configured (OPENAI_API_KEY is not set)")
    return OpenAIProvider(  # type: ignore[return-value]
        settings.openai_api_key,
        extraction_model=settings.ai_extraction_model,
        chat_model=settings.ai_chat_model,
        embedding_model=settings.ai_embedding_model,
        embedding_dimensions=settings.ai_embedding_dimensions,
        timeout=settings.ai_timeout_seconds,
        max_retries=settings.ai_max_retries,
    )


def _embedder(settings: Settings) -> AIProvider:
    """The provider used for embeddings when chat/extraction run on Claude."""
    name = settings.embedding_provider_name
    if name == "gemini":
        return _gemini(settings)
    if name == "openai":
        return _openai(settings)
    if name == "fake":
        return FakeProvider(settings.ai_embedding_dimensions, demo=True)  # type: ignore[return-value]
    return _unavailable("No embedding provider configured (set GEMINI_API_KEY or OPENAI_API_KEY): search over documents is disabled")


def build_provider(settings: Settings) -> AIProvider:
    if settings.ai_provider == "fake":
        return FakeProvider(settings.ai_embedding_dimensions, demo=True)  # type: ignore[return-value]
    if settings.ai_provider == "gemini":
        return _gemini(settings)
    if settings.ai_provider == "openai":
        return _openai(settings)
    if settings.ai_provider == "claude":
        if not settings.anthropic_api_key:
            return _unavailable("AI is not configured (ANTHROPIC_API_KEY is not set)")
        claude = ClaudeProvider(
            settings.anthropic_api_key,
            model=settings.anthropic_model,
            extraction_model=settings.anthropic_extraction_model,
            base_url=settings.anthropic_base_url,
            timeout=settings.ai_timeout_seconds,
            max_retries=settings.ai_max_retries,
        )
        return CompositeProvider(claude, _embedder(settings))  # type: ignore[return-value]
    return _unavailable("AI features are disabled (AI_PROVIDER=none)")


def build_odoo_chat_provider(settings: Settings, default: AIProvider) -> AIProvider:
    """GWAI uses Anthropic Messages; reuse that adapter without changing other AI flows."""
    if settings.odoo_chat_provider == "inherit":
        return default
    if not settings.odoo_chat_api_key:
        return _unavailable("Odoo chat is not configured (ODOO_CHAT_API_KEY is not set)")
    provider = ClaudeProvider(
        settings.odoo_chat_api_key,
        base_url=settings.odoo_chat_base_url,
        model=settings.odoo_chat_model,
        timeout=min(settings.ai_timeout_seconds, 25), max_retries=0,
    )
    provider.name = "deepseek-gwai"
    return provider  # type: ignore[return-value]
