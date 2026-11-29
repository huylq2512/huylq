# Security, testing and performance notes

## Security controls (and the test that proves each one)

| Control | Where | Test |
|---|---|---|
| Argon2id passwords, JWT with fixed algorithm, logout revocation (Redis), fail-closed | `core/security.py`, `modules/auth` | `test_security.py`, `test_auth_api.py` |
| Every non-public endpoint rejects anonymous calls (swept from the OpenAPI schema) | `api/dependencies.py` | `test_security_matrix.py` |
| RBAC by permission, re-read from the DB on each request | `require_permission` | `test_rbac_api.py` |
| Last-admin protection with a row lock (race tested at service level) | `modules/users/service.py` | `test_rbac_api.py` (mutation-checked) |
| Upload validation: extension whitelist + magic bytes, size cap, sanitized names, no path from user input | `modules/documents` | `test_document_validation.py`, `test_documents_api.py` |
| Document permissions applied in SQL before retrieval; Odoo-sourced docs re-checked in Odoo as the asking user (fail closed) | `ai/rag/retrieval.py` | `test_rag_api.py` (mutation-checked) |
| Prompt injection: untrusted text only ever delimited as data, tools whitelisted + permission-checked, sensitive actions need approval | `ai/agents`, `ai/rag`, `ai/extraction` | `test_agent_api.py`, `test_rag_api.py`, `test_extractions_api.py` |
| Approval bound to SHA-256 of (user, tool, arguments), single execution under concurrency, expiry, tamper detection | `ai/agents/runtime.py` | `test_agent_api.py` (3 mutations verified to fail the suite) |
| AI never computes money/stock; Odoo does; quotations stay drafts; bills are never posted | `integrations/odoo/gateway.py`, addon | `test_odoo_gateway.py`, `test_odoo_live.py`, addon tests |
| Odoo ACL/record rules apply (calls use the user's own credentials, no sudo) | `integrations/odoo/factory.py` | `test_odoo_live.py::test_odoo_acl_limits_a_restricted_user` (real Odoo) |
| HMAC-signed Odoo -> API calls, timestamp window, constant-time compare, raw-body signing; vectors shared with the addon's tests | `integrations/odoo/signing.py` | `test_signing.py`, `test_odoo_inbound.py`, real end-to-end run |
| Webhook SSRF guard (allow-listed origins) | `integrations/odoo/callbacks.py` | `test_signing.py`, `test_odoo_inbound.py` |
| Odoo credentials encrypted at rest (Fernet), never logged | `integrations/odoo/credentials.py` | `test_odoo_integration_api.py` |
| MCP: bearer JWT verified by the SDK hook, DNS-rebinding host check, per-user permissions, rate limit, sensitive tools only propose | `mcp/` | `test_mcp.py` |
| Rate limit (Redis) + per-user daily token budget | `ai/guardrails/limits.py` | `test_agent_api.py` |
| Errors never leak internals; uniform body with request id | `core/exceptions.py` | `test_health_and_errors.py`, `test_security_matrix.py` |
| No secrets in logs/DB logs (usage logs hold metadata only) | `ai/monitoring` | `test_extractions_api.py` |

## Automated tests
```bash
cd backend
python -m pytest                       # unit + integration (needs db + redis); live-Odoo tests skip if Odoo is down
python -m pytest -m "not integration"  # unit only
python -m pytest -m odoo               # gateway against a real Odoo 18 (docker compose -f infrastructure/docker-compose.odoo.yml up -d)
powershell infrastructure/odoo/run-tests.ps1   # the Odoo addon's own tests (46) in a throw-away database
```
Integration tests create their own `<db>_test` database from the real Alembic migrations and use Redis DB 15.

## Performance snapshot (development laptop, one uvicorn worker in Docker, fake AI provider)
Measured with `backend/scripts/perf_check.py` (400 requests per cell). Re-run it on your target hardware.

| Endpoint | c=1 p50 / p95 | c=10 p50 / p95 | c=40 p50 / p95 |
|---|---|---|---|
| GET /health | 2.4 / 3.2 ms | 11 / 66 ms | 101 / 499 ms |
| GET /health/ready | 4.5 / 5.9 ms | 26 / 71 ms | 93 / 149 ms |
| GET /users/me | 6.8 / 8.8 ms | 54 / 95 ms | 193 / 369 ms |
| GET /documents | 9.4 / 10.9 ms | 78 / 106 ms | 310 / 574 ms |
| POST /auth/login (Argon2) | 77 / 183 ms | 509 / 938 ms | 1634 / 2281 ms |

Throughput is roughly 100-450 requests/s per worker depending on the endpoint; login is bounded by Argon2 CPU cost (~17/s). `POST /knowledge/search` was
dominated by the built-in rate limit (HTTP 429, by design: 20 AI requests/user/minute), so it is not a meaningful latency number here. No test with a real AI provider was run.

## Known limitations
- The Gemini adapter was run live (extraction, embeddings, function calling with thought signatures, RAG, agent with real Odoo). Live findings fixed: v1beta API version, thinking budgets (2.5 models were 50-70 s per call; `gemini-3.5-flash` answers in 1-3 s), returning parallel tool calls as ONE model turn. The free tier allows ~20 generation requests/day/model; use a billed key for real work.
- The Claude adapter (`app/ai/providers/claude_provider.py`: forced-tool structured output, tool_use/tool_result batching, base_url override) is covered by stubbed-client tests; the key supplied so far was rejected by Anthropic (401), so it has **not** been run live.
- The OpenAI adapter is written against the installed SDK's real signatures and unit-checked with a stubbed client, but **never called live**. Other AI tests use a deterministic fake provider.
- The Odoo review wizard's browser UI was not clicked through (its logic is covered by tests; views load at install).
- Scanned PDFs/images are extracted with the multimodal model but are not indexed for search (no OCR step).
- Background jobs run in-process (re-queued on restart), not in Celery workers.
- Login has no brute-force lockout yet; tokens are not refreshable; registering an existing email reveals that it exists.
- MCP over stdio is not provided (HTTP transport only). The Claude Desktop/Cursor connection was not tested with those clients; protocol behaviour is covered by JSON-RPC tests against the mounted server.
