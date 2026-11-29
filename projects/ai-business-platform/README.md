# AI Business Management Platform

An AI layer for **Odoo 18**: invoice extraction, a permission-aware knowledge base (RAG), a tool-using sales/inventory
agent with human approval, and an MCP server. **Odoo is the source of truth**; this platform owns the AI side
(FastAPI + PostgreSQL/pgvector + Redis) and never touches Odoo's database.

```
 Odoo 18 + addon  <--signed HTTPS-->  FastAPI  --> PostgreSQL + pgvector (documents, chunks, AI logs)
 (ACL, workflows,                        |  \--> Redis (revocation, rate limits)
  accounting, stock)  <--JSON-RPC as the user--  Business Gateway   Gemini / OpenAI (optional)
                                         \--> MCP server (/mcp) for Claude Desktop, Cursor, ...
```

## What works (all verified by running it; see docs/05)
| Capability | Where |
|---|---|
| Auth (JWT, Argon2id, logout revocation), RBAC, user/role admin | `backend/app/modules` |
| Document upload/download with validation, per-user/role/company visibility | `modules/documents` |
| **Business Gateway** + Odoo JSON-RPC client (timeouts, retries, typed errors, per-user credentials, integration log) | `app/integrations` |
| **Invoice extraction**: AI -> validated draft -> human review -> confirm (never auto-posts) | `app/ai/extraction`, Odoo wizard |
| **RAG**: chunking, pgvector, rerank, citations, "no evidence = no model call", Odoo-delegated permissions | `app/ai/rag` |
| **Agent**: function calling, multi-step tools, memory, approvals bound to the exact action | `app/ai/agents`, `app/ai/tools` |
| **MCP server** (9 tools, 4 resources) over streamable HTTP with bearer auth | `app/mcp` |
| AI usage/cost tracking, rate limits, token budgets | `app/ai/monitoring`, `/api/v1/ai/usage` |
| **Odoo addon** `ai_business_integration` (extract button, review wizard, sync outbox, price API, audit log) | `odoo-addons/` |

AI providers: **Gemini** (`AI_PROVIDER=gemini`, default; `GEMINI_API_KEY`), **Claude** (`AI_PROVIDER=claude`; `ANTHROPIC_API_KEY`, optional `ANTHROPIC_BASE_URL`; Claude has no embeddings so search still uses Gemini/OpenAI embeddings), OpenAI (`AI_PROVIDER=openai`) or an offline demo provider (`fake`). Without a key everything except the AI calls themselves keeps working (they answer 503).

## Quick start (Windows PowerShell; Linux: see docs/04-deployment.md)
Prerequisites: Docker Desktop, Python 3.12 (for local development/tests).
```powershell
Copy-Item .env.example .env        # then fill secrets (docs/04-deployment.md shows how to generate them)

# 1. the platform: db + redis + backend (migrations and RBAC seed run on start)
docker compose --env-file .env -f infrastructure/docker-compose.yml up -d --build
docker compose --env-file .env -f infrastructure/docker-compose.yml exec backend `
  python -m app.modules.users.create_admin --email you@example.com --full-name "Your Name"

# 2. Odoo 18 with the addon, demo data, on http://127.0.0.1:8069 (admin/admin, test only)
powershell -ExecutionPolicy Bypass -File infrastructure\odoo\bootstrap.ps1
```
API: http://127.0.0.1:8000 (Swagger at `/docs` unless `APP_ENV=production`). Then link your Odoo account:
`PUT /api/v1/integrations/odoo/credentials {"login": "...", "secret": "<password or Odoo API key>"}`.

Local development (backend on the host): see `backend/` — `py -3.12 -m venv .venv`, `pip install -r requirements-dev.txt`,
`alembic upgrade head`, `python -m app.modules.auth.seed`, `uvicorn app.main:create_app --factory --reload`.

## API overview
| Area | Endpoints |
|---|---|
| Auth/users | `POST /api/v1/auth/{register,login,logout}`, `GET /users/me`, admin: `/users`, `/roles` |
| Documents | `POST/GET /api/v1/documents`, `/{id}`, `/{id}/download`, `PATCH`, `DELETE` |
| Extraction | `POST /api/v1/extractions` -> poll `GET /{id}` -> `PUT /{id}/confirm` (422 while errors remain) / `POST /{id}/reject` |
| Knowledge | `POST /api/v1/knowledge/index/{doc}`, `/search`, `/ask` |
| Agent | `POST /api/v1/agent/chat`, `POST /api/v1/agent/approvals/{id}/decision`, `GET /approvals`, `/conversations` |
| Odoo link | `PUT/GET/DELETE /api/v1/integrations/odoo/credentials`, `GET /ping`, `GET /logs` |
| Monitoring | `GET /api/v1/ai/usage`, `/ai/executions` |
| From Odoo (HMAC-signed) | `/api/v1/odoo-integration/{ping,extractions,documents/sync}` — contract in `docs/03` |
| MCP | `POST /mcp/` with `Authorization: Bearer <access token>` (JSON-RPC: `tools/list`, `tools/call`, `resources/read`) |

Errors are always `{"error": {"code", "message", "request_id", "details"}}`.

### Using the MCP server
Obtain a token with `POST /api/v1/auth/login`, then point an MCP client that supports streamable HTTP at
`https://<host>/mcp/` with the header `Authorization: Bearer <token>`. Tools: `odoo_search_customers`, `odoo_get_customer`,
`odoo_search_products`, `odoo_get_product_price`, `odoo_check_inventory`, `odoo_search_orders`, `odoo_get_order`,
`odoo_create_draft_quotation` (only *proposes*: a human approves in the platform), `search_documents`. Every call runs with the
caller's permissions and their own Odoo rights, is rate-limited and is logged. (Tested with raw JSON-RPC; Claude Desktop/Cursor themselves were not tested.)

## Tests
```powershell
cd backend
python -m pytest                 # 350+ tests: unit + integration (needs `docker compose up -d db redis`)
python -m pytest -m odoo         # gateway against a REAL Odoo 18 (needs the Odoo stack running)
powershell infrastructure\odoo\run-tests.ps1   # the addon's 46 tests, throw-away database
python scripts/perf_check.py --email ... --password ...    # latency/throughput snapshot
```

## Documentation
`docs/01` architecture & original schema plan · `docs/02` Odoo integration decisions · `docs/03` Odoo<->FastAPI contract ·
`docs/04` deployment · `docs/05` security controls, test map, performance, known limitations · `docs/odoo-addon.md` the addon.

## Honest status
- **Gemini was exercised live** (real key, `gemini-3.5-flash` + `gemini-embedding-001`) together with a real Odoo 18: document indexing, Vietnamese RAG answers with citations, invoice extraction, agent lookups and multi-step stock questions, a quotation created as an Odoo draft after approval, MCP calls. The OpenAI and Claude adapters are tested against stubbed SDK clients only (no live call: no valid key was available).
- **Free-tier quota:** a free Gemini key allows only ~20 generation requests per model per day (HTTP 429 `RESOURCE_EXHAUSTED`). That is enough for a demo but not for real use: enable billing on the Google project. The agent retries transient errors and still reports an already-executed approval truthfully when the model is rate-limited afterwards.
- The final live run after the last fix could not be repeated because the daily quota was exhausted; that fix is covered by integration tests (including a simulated quota error).
- Odoo's review wizard was verified through tests and module install, not clicked through in a browser.
- Full list of limitations: `docs/05-security-and-quality.md`.
