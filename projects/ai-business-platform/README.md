# AI Business Management Platform · Tổng quan

Dịch vụ AI cho **Odoo 18**, gồm addon Odoo và backend **FastAPI + PostgreSQL/pgvector + Redis**. Odoo giữ dữ liệu nghiệp vụ, phân quyền và quy trình xác nhận. Backend quản lý model AI, tri thức, agent và nhật ký sử dụng.

Phạm vi chat đã được cập nhật lúc **15:00 ngày 02/12/2026 (UTC+07:00)**: từ chối câu hỏi kiến thức chung/lập trình, chỉ hỗ trợ tra cứu nghiệp vụ nêu dưới đây. Đã kiểm tra trên UI: câu Python bị từ chối, Office Chair vẫn tra được. Quy tắc hiện quản lý trong backend, chưa có màn hình chỉnh sửa trên Odoo.

## Người dùng làm được gì?

| Tính năng | Thao tác | Kết quả |
|---|---|---|
| Chat **Odoo AI** | Discuss → Direct messages → Odoo AI, hoặc menu chat góc phải | Hỏi sản phẩm, tổng số loại/biến thể sản phẩm, giá, tồn kho, khách hàng, đơn bán; có lịch sử riêng theo người dùng |
| Trích xuất hóa đơn | Đính kèm hóa đơn vào vendor bill → AI Extract → Review AI extraction | Xem/sửa kết quả, xác nhận đã kiểm tra rồi áp dụng vào hóa đơn nháp; không tự hạch toán |
| Tri thức tài liệu | Upload/đồng bộ tài liệu → index → hỏi qua knowledge API | Trả lời có dẫn nguồn và kiểm tra quyền tài liệu |
| Agent nghiệp vụ | Agent API/MCP | Tra cứu dữ liệu và đề xuất báo giá; thao tác ghi phải qua luồng duyệt riêng |

Chat Discuss hiện hỗ trợ **chỉ đọc**; quyền Odoo và công ty đang chọn của người hỏi vẫn được áp dụng. Hỏi đáp tri thức và luồng duyệt báo giá qua API/MCP là các luồng riêng, chưa được đưa toàn bộ vào chat Discuss.

## Luồng Odoo AI

```text
Người dùng gửi tin nhắn trong Discuss
  → addon tạo ai.chat.request và báo đã nhận câu hỏi
  → cron nền gọi POST /api/v1/odoo-integration/chat/turn có chữ ký HMAC
  → model chọn công cụ tra cứu
  → Odoo chạy công cụ bằng quyền người hỏi, gửi kết quả cho model
  → Odoo AI đăng câu trả lời vào cuộc chat native
```

Tối đa 5 câu hỏi/phút/người, 6 lượt model/công cụ/câu hỏi, 25 giây/lượt model. Khi model quá tải hoặc chậm, Odoo AI đăng thông báo lỗi để người dùng thử lại.

## Chạy local bằng Docker trên Linux

Thực hiện trong thư mục `projects/ai-business-platform`:

```bash
cp .env.example .env  # Chỉ làm lần đầu; điền secret và key cục bộ.
docker compose --env-file .env -f infrastructure/docker-compose.yml up -d --build
docker compose --env-file .env -f infrastructure/docker-compose.odoo.yml \
  -f infrastructure/docker-compose.odoo-ai.yml up -d
```

Khởi tạo database/addon theo [hướng dẫn triển khai](docs/04-deployment.md) và [addon](docs/odoo-addon.md). File compose bổ sung nối Odoo vào mạng backend; cần dùng cả hai file Odoo khi tạo lại container.

| Dịch vụ local | Địa chỉ |
|---|---|
| Odoo | http://127.0.0.1:8069 |
| Backend | http://127.0.0.1:8000 |
| API docs | `/docs` khi backend không chạy production |

Trong **Settings → AI Integration**, URL nội bộ là `http://backend:8000`; shared secret phải khớp `ODOO_INTEGRATION_SHARED_SECRET` ở backend. URL callback nội bộ là `http://odoo:8069` khi hai service cùng mạng. Không dùng API key model làm shared secret.

Backend chọn provider qua `.env`: `AI_PROVIDER`, khóa tương ứng và model. Hermes là [dự án riêng](../hermes-deepseek/README.md); cấu hình GWAI/DeepSeek của Hermes không tự áp dụng cho backend này.

## Cấu trúc và tài liệu

- `backend/app/api/`: API, xác thực và các route Odoo gọi vào.
- `backend/app/ai/`: provider, extraction, RAG, agent, tools và monitoring.
- `backend/app/integrations/`: business gateway và Odoo JSON-RPC.
- `odoo-addons/ai_business_integration/`: addon, chat Discuss, wizard và cron.
- `infrastructure/`: Docker Compose và công cụ khởi tạo Odoo.
- [Cấu hình và vận hành addon](docs/odoo-addon.md).
- [Sơ đồ gọi AI theo từng action Odoo](docs/diagrams/README.md).
- [Nhật ký công việc và bàn giao theo giờ Việt Nam](docs/worklogs/2026-12-02.md).

## Cập nhật provider lúc 14:45 ngày 02/12/2026 (UTC+07:00)

Chat Discuss đã tạm chuyển sang **DeepSeek `deepseek-v4-pro` qua GWAI** và trả lời thành công câu hỏi về Office Chair trên giao diện Odoo. **Gemini vẫn giữ cho extraction, embeddings, RAG và agent/MCP**. Hai lượt gọi model đều HTTP 200; 30 test unit liên quan và 16 test inbound integration đã qua. Xem [cấu hình chuyển lại Gemini](docs/odoo-addon.md#temporary-deepseek-override-for-discuss).

## Trạng thái kiểm thử trước khi chuyển provider ngày 02/12/2026

Addon đã qua **56 test, 0 failed, 0 errors**. Backend đã qua **16 test integration inbound** và **4 test unit cho Discuss**, cùng bộ unit đã chạy trong phiên làm việc. Đã xác nhận Odoo AI riêng với OdooBot, nhận câu hỏi và hiển thị phản hồi lỗi trên giao diện native.

**Còn chờ test sử dụng:** model Gemini đang cấu hình trả HTTP 503 do quá tải khi gọi thật. Chưa xác nhận được câu trả lời tra cứu thành công trên UI. Người dùng sẽ test tiếp sau; không đổi sang dữ liệu giả để coi như thành công.

Các chi tiết kỹ thuật và hướng dẫn API bên dưới được giữ để phát triển/vận hành.

---

An AI layer for **Odoo 18**: invoice extraction, a permission-aware knowledge base (RAG), a tool-using sales/inventory
agent with human approval, and an MCP server. **Odoo is the source of truth**; this platform owns the AI side
(FastAPI + PostgreSQL/pgvector + Redis) and never touches Odoo's database.

```
 Odoo 18 + addon  <--signed HTTPS-->  FastAPI  --> PostgreSQL + pgvector (documents, chunks, AI logs)
 (ACL, workflows,                        |  \--> Redis (revocation, rate limits)
  accounting, stock)  <--JSON-RPC as the user--  Business Gateway   Gemini / OpenAI (optional)
                                         \--> MCP server (/mcp) for Claude Desktop, Cursor, ...
```

## Capabilities (verification details: docs/05 and dated worklog)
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
| **Odoo AI in Discuss**: separate private AI contact, products/prices/stock/customers/orders, native chat notifications | `odoo-addons/ai_business_integration/models/discuss_channel.py` |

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
| From Odoo (HMAC-signed) | `/api/v1/odoo-integration/{ping,extractions,documents/sync,chat/turn}` — contract in `docs/03` |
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
powershell infrastructure\odoo\run-tests.ps1   # the addon's 56 tests (2026-12-02), throw-away database
python scripts/perf_check.py --email ... --password ...    # latency/throughput snapshot
```

## Documentation
`docs/01` architecture & original schema plan · `docs/02` Odoo integration decisions · `docs/03` Odoo<->FastAPI contract ·
`docs/04` deployment · `docs/05` security controls, test map, performance, known limitations · `docs/odoo-addon.md` the addon.

## Earlier verification notes and remaining limitations
- **Gemini was exercised live** (real key, `gemini-3.5-flash` + `gemini-embedding-001`) together with a real Odoo 18: document indexing, Vietnamese RAG answers with citations, invoice extraction, agent lookups and multi-step stock questions, a quotation created as an Odoo draft after approval, MCP calls. The OpenAI and Claude adapters are tested against stubbed SDK clients only (no live call: no valid key was available).
- **Earlier quota observation:** a previous live run hit HTTP 429 `RESOURCE_EXHAUSTED`. Limits depend on the configured model and account; check the provider account before further live testing. The agent retries transient errors and still reports an already-executed approval truthfully when the model is rate-limited afterwards.
- The final live run after the last fix could not be repeated because the daily quota was exhausted; that fix is covered by integration tests (including a simulated quota error).
- Odoo's review wizard was verified through tests and module install, not clicked through in a browser.
- Full list of limitations: `docs/05-security-and-quality.md`.
