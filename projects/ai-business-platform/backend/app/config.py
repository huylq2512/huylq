"""Application settings, loaded from environment variables (12-factor).

Settings are created through `get_settings()` and injected where needed,
instead of being a module-level mutable global.
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# <repo root>/.env  (backend/app/config.py -> parents[2] is the repo root)
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",  # .env also holds vars used by other components
    )

    app_name: str = "AI Business Management Platform"
    app_env: Literal["development", "test", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    api_prefix: str = "/api/v1"

    # Required (no default): the app fails fast at startup if they are missing.
    database_url: str  # e.g. postgresql+asyncpg://user:pass@host:port/db
    redis_url: str  # e.g. redis://127.0.0.1:6379/0
    secret_key: str = Field(min_length=32)  # signs JWTs; generate with secrets.token_urlsafe(48)

    # Pinned to one algorithm; decoding never trusts the algorithm named in the token header.
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0)

    health_check_timeout_seconds: float = 2.0

    # --- documents ---
    storage_dir: Path = ENV_FILE.parent / "storage"
    max_upload_bytes: int = Field(default=20 * 1024 * 1024, gt=0)

    # --- AI (all optional: the platform keeps working when AI is unavailable) ---
    # "openai" needs OPENAI_API_KEY; "fake" is a deterministic offline provider for tests/demos;
    # "none" disables AI features (they answer 503) while everything else keeps working.
    ai_provider: Literal["openai", "gemini", "claude", "fake", "none"] = "openai"
    # Claude has no embedding API, so with AI_PROVIDER=claude embeddings come from another
    # provider: "auto" = Gemini if GEMINI_API_KEY is set, else OpenAI if OPENAI_API_KEY is set.
    ai_embedding_provider: Literal["auto", "gemini", "openai", "fake", "none"] = "auto"
    anthropic_api_key: str | None = None
    anthropic_base_url: str | None = None  # an Anthropic-compatible gateway; default api.anthropic.com
    anthropic_model: str = "claude-sonnet-5-5"  # chat and function calling
    anthropic_extraction_model: str | None = None  # defaults to anthropic_model
    openai_api_key: str | None = None
    gemini_api_key: str | None = None  # Google AI Studio key ("AIza...")
    gemini_model: str = "gemini-3.5-flash"  # chat, function calling, multimodal extraction
    gemini_embedding_model: str = "gemini-embedding-001"  # resized to ai_embedding_dimensions
    ai_extraction_model: str = "gpt-4o"  # must support image input + structured outputs
    ai_chat_model: str = "gpt-4o"  # must support function calling
    ai_embedding_model: str = "text-embedding-3-small"
    ai_embedding_dimensions: int = 1536  # the pgvector column is created with this size
    ai_timeout_seconds: float = Field(default=60.0, gt=0)
    ai_max_retries: int = Field(default=2, ge=0, le=5)
    # Optional temporary override for Discuss only; extraction/RAG keep AI_PROVIDER.
    odoo_chat_provider: Literal["inherit", "deepseek_gwai"] = "inherit"
    odoo_chat_api_key: str | None = None
    odoo_chat_base_url: str = "https://1gw.gwai.cloud"
    odoo_chat_model: str = "deepseek-v4-pro"
    # JSON: {"model-name": {"input_per_1m": 2.5, "output_per_1m": 10.0}} in USD. Prices change, so
    # they are configuration; without an entry the cost of a call is stored as unknown (NULL).
    ai_model_prices: dict[str, dict[str, float]] = Field(default_factory=dict)

    public_base_url: str = "http://127.0.0.1:8000"  # how clients reach this API (MCP metadata)
    # Host header values the MCP endpoint accepts (DNS-rebinding protection). In production set
    # this to your public host name(s); "*" wildcards the port: "api.example.com:*".
    mcp_allowed_hosts: list[str] = Field(default_factory=lambda: ["127.0.0.1:*", "localhost:*"])

    # --- guardrails ---
    ai_rate_limit_per_minute: int = Field(default=20, gt=0)  # AI requests per user per minute
    ai_daily_token_limit: int = Field(default=200_000, gt=0)  # tokens per user per rolling 24 h
    agent_max_steps: int = Field(default=8, gt=0, le=20)  # model calls per agent run
    agent_tool_timeout_seconds: float = Field(default=20.0, gt=0)
    agent_memory_items: int = Field(default=40, gt=0)  # conversation items sent to the model
    approval_ttl_minutes: int = Field(default=30, gt=0)

    # --- Odoo integration (all optional: the app runs without Odoo) ---
    odoo_url: str | None = None  # e.g. http://127.0.0.1:8069
    odoo_db: str | None = None
    odoo_timeout_seconds: float = Field(default=15.0, gt=0)
    odoo_max_retries: int = Field(default=2, ge=0, le=5)
    # Fernet key (urlsafe base64, 32 bytes) used to encrypt users' stored Odoo credentials.
    credential_encryption_key: str | None = None
    # Shared secret for requests coming FROM Odoo (docs/03-odoo-fastapi-contract.md).
    odoo_integration_shared_secret: str | None = None
    # Origins (scheme://host:port) Odoo may ask us to call back, besides ODOO_URL itself.
    # e.g. ["http://host.docker.internal:8069"] when Odoo and this API run in Docker.
    odoo_callback_allowed_origins: list[str] = Field(default_factory=list)

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def embedding_provider_name(self) -> str:
        """Which provider produces embeddings for the current configuration."""
        if self.ai_provider in ("gemini", "openai", "fake"):
            return self.ai_provider
        if self.ai_provider == "none":
            return "none"
        choice = self.ai_embedding_provider  # ai_provider == "claude"
        if choice == "auto":
            return "gemini" if self.gemini_api_key else "openai" if self.openai_api_key else "none"
        return choice

    @property
    def active_embedding_model(self) -> str:
        """The embedding model in use (recorded with every stored chunk)."""
        name = self.embedding_provider_name
        if name == "gemini":
            return self.gemini_embedding_model
        return "fake-embedding" if name == "fake" else self.ai_embedding_model


@lru_cache
def get_settings() -> Settings:
    return Settings()
