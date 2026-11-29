"""Small load check: latency percentiles and error counts under concurrency.

    python scripts/perf_check.py --base http://127.0.0.1:8000 --email you@example.com --password ...

Not a benchmark of the hardware you will deploy on: run it against that environment. It measures
the endpoints that matter for the platform's own overhead (no real AI provider is involved when
the server runs with AI_PROVIDER=fake).
"""

import argparse
import asyncio
import statistics
import time

import httpx


async def worker(client: httpx.AsyncClient, make_request, count: int, latencies: list[float], errors: list[int]) -> None:
    for _ in range(count):
        started = time.perf_counter()
        try:
            response = await make_request(client)
            if response.status_code >= 400:
                errors.append(response.status_code)
        except httpx.HTTPError:
            errors.append(0)
        latencies.append((time.perf_counter() - started) * 1000)


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(len(ordered) * p))]


async def run(name: str, base: str, make_request, concurrency: int, total: int) -> None:
    latencies: list[float] = []
    errors: list[int] = []
    limits = httpx.Limits(max_connections=concurrency)
    async with httpx.AsyncClient(base_url=base, limits=limits, timeout=30) as client:
        started = time.perf_counter()
        await asyncio.gather(*(worker(client, make_request, total // concurrency, latencies, errors) for _ in range(concurrency)))
        elapsed = time.perf_counter() - started
    print(
        f"{name:<28} c={concurrency:<3} n={len(latencies):<5} rps={len(latencies) / elapsed:7.1f} "
        f"p50={statistics.median(latencies):7.1f}ms p95={percentile(latencies, 0.95):7.1f}ms "
        f"p99={percentile(latencies, 0.99):7.1f}ms errors={len(errors)} {sorted(set(errors)) or ''}"
    )


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--requests", type=int, default=400)
    args = parser.parse_args()

    async with httpx.AsyncClient(base_url=args.base, timeout=30) as client:
        login = await client.post("/api/v1/auth/login", json={"email": args.email, "password": args.password})
        login.raise_for_status()
        auth = {"Authorization": f"Bearer {login.json()['access_token']}"}

    async def health(c): return await c.get("/health")
    async def ready(c): return await c.get("/health/ready")
    async def me(c): return await c.get("/api/v1/users/me", headers=auth)
    async def documents(c): return await c.get("/api/v1/documents", headers=auth)
    async def search(c): return await c.post("/api/v1/knowledge/search", headers=auth, json={"query": "refund policy"})
    async def do_login(c): return await c.post("/api/v1/auth/login", json={"email": args.email, "password": args.password})

    for concurrency in (1, 10, 40):
        for name, request, total in (
            ("GET /health", health, args.requests), ("GET /health/ready (db+redis)", ready, args.requests),
            ("GET /users/me (auth+db)", me, args.requests), ("GET /documents", documents, args.requests),
            ("POST /knowledge/search", search, args.requests // 2),
            ("POST /auth/login (argon2)", do_login, args.requests // 8),
        ):
            await run(name, args.base, request, concurrency, max(total, concurrency))
        print()


asyncio.run(main())
