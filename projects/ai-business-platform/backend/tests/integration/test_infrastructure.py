"""Smoke tests against the real development stack (database + Redis from docker compose).

Run with:  pytest -m integration   (needs `docker compose up -d db redis` and `alembic upgrade head`)
"""

import asyncio

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import text

from app.config import get_settings
from app.main import create_app

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


@pytest_asyncio.fixture
async def live():
    """The app with its real lifespan, driven in the SAME event loop as the test."""
    app = create_app(get_settings())
    started, stop = asyncio.Event(), asyncio.Event()

    async def run_lifespan() -> None:  # one task enters and exits (anyio task groups in MCP)
        async with app.router.lifespan_context(app):
            started.set()
            await stop.wait()

    task = asyncio.create_task(run_lifespan())
    await started.wait()
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            client.app = app
            yield client
    finally:
        stop.set()
        await task


async def test_readiness_against_real_database_and_redis(live):
    response = await live.get("/health/ready")

    assert response.status_code == 200
    assert response.json()["checks"] == {"database": "ok", "redis": "ok"}


async def test_pgvector_extension_is_installed(live):
    async with live.app.state.engine.connect() as conn:
        result = await conn.execute(text("SELECT extname FROM pg_extension WHERE extname = 'vector'"))

    assert result.scalar_one_or_none() == "vector"
