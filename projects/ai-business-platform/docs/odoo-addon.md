# Odoo addon `ai_business_integration`

Odoo 18 Community addon implementing the Odoo half of `docs/03-odoo-fastapi-contract.md`.
Location: `odoo-addons/ai_business_integration`. Depends on `account`, `sale_management`, `stock`, `mail`.

## What it does

| Area | Behaviour |
|---|---|
| AI invoice extraction | Button **AI Extract** on draft vendor bills with a PDF/PNG/JPEG attachment. The file is POSTed (signed, multipart); the AI answers `202` and Odoo never waits. Status badge + "AI Extraction" tab + chatter notes on the bill. |
| Results | FastAPI calls the signed webhook `/ai_integration/api/v1/extraction_callback`; Odoo then fetches the result with a signed GET. A cron (every minute) polls pending/processing bills as fallback, re-sends undelivered POSTs (same `X-Request-Id`) and times out extractions after 24 h. |
| Review wizard | **Review AI extraction** shows header fields + lines with status/confidence, highlights `uncertain`/`missing`, lets the user edit everything, and requires an explicit "I have reviewed" tick. On confirm it writes DRAFT bill lines through the ORM. `action_post` is never called. |
| Matching | Vendor by tax code (normalised) then exact name; never auto-created unless "Create vendor if not found" is ticked. Product by exact `default_code`. Tax only if exactly one purchase tax has the extracted percentage; otherwise Odoo defaults apply. Account always comes from Odoo defaults. Nothing is invented. |
| Validation | Required: invoice number, vendor, total > 0, at least one line, quantity > 0; `sum(qty*price) + tax = total` within 0.01; date sanity; duplicate check (same vendor + `ref` + total on any other bill, any state) blocks unless "Create anyway" is ticked. |
| Audit log | `ai.execution` (Accounting > Configuration > AI Integration > Execution Log): one row per call (request id, user, operation, record, HTTP status, attempts, duration, error). No secret, no document content. Purged after 90 days. |
| Quotations | `sale.order` gets `ai_generated`, `ai_execution_id`, `ai_request_ref`. When FastAPI creates a quotation over JSON-RPC with `ai_generated=True`, Odoo adds an audit row and a chatter note. States/computations are untouched. |
| Document sync (outbox) | `ir.attachment` create/write/unlink only enqueue rows in `ai.sync.queue` (same transaction, no HTTP). A cron (5 min) sends `POST documents/sync` with retry/backoff; checksum de-duplication is done by FastAPI. |
| Public API | `ai.api.get_product_price(product_id, partner_id=False, quantity=1.0, pricelist_id=False)`, public wrapper over the native pricelist engine, runs with the caller's rights. Pricelist: given id, else partner's, else first active one of the company, else (pricelists disabled) the product list price with `pricelist_id=False`. |

## Configuration

### Odoo AI in Discuss

After upgrading `ai_business_integration`, refresh the Odoo browser tab. A separate
**Odoo AI** contact appears in Discuss → Direct Messages and the top-right native
chat menu. The **Odoo AI** menu under Discuss reopens the chat if it was unpinned.
OdooBot remains unchanged. Each internal user has their own two-person channel;
new internal accounts get one automatically.

Examples: `Có sản phẩm ghế văn phòng không?`, `Sản phẩm này còn bao nhiêu hàng?`,
`Giá sản phẩm này là bao nhiêu?`. Follow-up questions use the last four successful
question/answer pairs from the same user and company context.

The message hook only enqueues an `ai.chat.request` and acknowledges the question.
It triggers the native cron immediately; the one-minute schedule is a fallback.
The worker calls the existing FastAPI provider through the HMAC-signed
`POST /api/v1/odoo-integration/chat/turn`. By default Discuss inherits the platform
provider. An optional override selects DeepSeek via GWAI for Discuss only;
there is no model API key in the browser and no extra platform login required.

The backend supplies read-only tool schemas from the existing registry. Odoo
validates the allowlist again and executes lookups with `with_user(sender)` and
the sender's captured active/allowed companies, **without sudo**. Current ACLs
and record rules apply; inventory lookups also require the Inventory user group.
The UI receives the final reply through native Discuss message notifications.

Supported tools: product search and catalog counts, customer search/details, product price, stock,
sales order search/details. This first Discuss integration is read-only: creating
or updating quotations still uses the platform agent's separate approval flow.
Model text is escaped before rendering. Chat history/job metadata stays in Odoo;
the stateless turn endpoint records usage and integration metadata in FastAPI.
Five questions per minute per user and six model/tool steps per question bound
the workload. Each model turn has a 25-second deadline; Discuss does not retry
HTTP calls on top of the model SDK's retries. A permission/provider failure is
posted as a visible reply, so an overloaded provider does not leave chat hanging.

### Product totals in Discuss

Questions such as “Mình đang có tổng bao nhiêu sản phẩm?” use the Discuss-only
`count_products` tool. It calls ORM `search_count` for `product.template` (product
types) and `product.product` (variants/SKUs), without pagination limits, sudo or raw
SQL. Counts include active catalog records visible under the sender's record rules
and company context. An optional name/reference filter supports scoped counts;
the empty filter counts the whole accessible catalog, regardless of prior searches.

Catalog counts do not represent physical stock quantities. Archived records are
excluded. Totals include all visible product kinds, including services. Product
search's 20-row limit must never be presented as the total catalog size.

### Discuss topic restriction

The backend restricts this chat to read-only lookups of company products, prices,
inventory, customers and sales orders. General knowledge, programming lessons,
write requests and mixed unrelated requests receive fixed scope help.

Before the first business-model turn, an isolated classifier sees the latest
question plus reference context. Only the exact `ALLOW` verdict permits a lookup;
malformed verdicts fail closed. Historical off-topic answers cannot authorize a
new question. The backend also suppresses unrestricted text before a current
lookup: without a tool call/result, only fixed scope/clarification help is returned.
Tool output from an earlier question does not satisfy this check.

The classifier and business call share the 25-second deadline; both token usages
are counted. The classifier is model-based and should not be treated as a formal
security boundary against every adversarial prompt. ACLs and tool allowlists
remain the data-access boundary. Scope rules currently live in
`backend/app/ai/agents/odoo_chat.py`; there is no Odoo admin editor for them yet.

Verified on **2026-12-02 at 15:00 (UTC+07:00)** in native Discuss: the Python
question was refused, then Office Chair lookup still returned real list prices.
Old messages stay in conversation history; new replies apply the updated rules.

### Temporary DeepSeek override for Discuss

Set these in the platform's local `.env` (keep Gemini's existing variables):

```dotenv
AI_PROVIDER=gemini
ODOO_CHAT_PROVIDER=deepseek_gwai
ODOO_CHAT_API_KEY=<key issued by GWAI>
ODOO_CHAT_BASE_URL=https://1gw.gwai.cloud
ODOO_CHAT_MODEL=deepseek-v4-pro
```

The gateway speaks Anthropic Messages (`/v1/messages`), so the existing Messages
adapter handles tool calls and results. Usage records identify it as `deepseek-gwai`.
Extraction, embeddings, RAG and the platform agent/MCP continue using `AI_PROVIDER`.
An invalid/missing override key reports a failure; it does not silently fall back.

Rebuild/recreate the backend after changing code/environment:

```bash
docker compose --env-file .env -f infrastructure/docker-compose.yml up -d --build backend
```

To return Discuss to Gemini, set `ODOO_CHAT_PROVIDER=inherit` and recreate the
backend. No Odoo database migration or chat-history reset is needed.

Verified on **2026-12-02 at 14:45 (UTC+07:00)**: a real Discuss question about
Office Chair completed two GWAI turns with HTTP 200 and displayed two products
and list prices in the native chat. Gemini configuration was retained.

### Connection settings

Settings > AI Integration (administrators), or `ir.config_parameter`:

| Key | Meaning |
|---|---|
| `ai_business_integration.api_base_url` | FastAPI origin, e.g. `http://host.docker.internal:8000`. `/api/v1/odoo-integration` is appended if missing. |
| `ai_business_integration.shared_secret` | HMAC secret (same as FastAPI `ODOO_INTEGRATION_SHARED_SECRET`). No default; without it every call fails with a clear message. |
| `ai_business_integration.callback_base_url` | URL of Odoo as seen by FastAPI (e.g. `http://host.docker.internal:8069`). Empty = no `callback_url` is sent, polling only. |
| `ai_business_integration.sync_models` | Comma separated models whose attachments are synchronised. Empty (default) = nothing. |

Set the secret without the UI: `ODOO_INTEGRATION_SHARED_SECRET=... infrastructure\odoo\bootstrap.ps1` (stored on bootstrap, value not printed).

For both stacks on the same Docker host, attach Odoo to the platform's network
using the integration override (the platform must already be running):

```bash
docker compose --env-file .env -f infrastructure/docker-compose.odoo.yml \
  -f infrastructure/docker-compose.odoo-ai.yml up -d
```

Use `http://backend:8000` as the AI service URL and `http://odoo:8069` as the
callback URL. In the platform `.env`, set `ODOO_CONTAINER_URL=http://odoo:8069`,
`ODOO_CALLBACK_ALLOWED_ORIGINS=["http://odoo:8069"]`, and the same
`ODOO_INTEGRATION_SHARED_SECRET` as the Odoo setting. Apply environment changes
with `docker compose --env-file .env -f infrastructure/docker-compose.yml up -d backend`.
Use both Odoo compose files for subsequent recreations to retain this network.
This avoids routing through host ports bound to `127.0.0.1`.

Groups: `AI Assistant User` (`ai_business_integration.group_ai_user`) implies `account.group_account_invoice` and is implied by `account.group_account_manager`. Only this group can start/review/apply extractions. The audit log is visible per user (own rows) and to accounting managers (all rows).

Webhook note: Odoo can only route `/ai_integration/...` when exactly one database is selectable (`dbfilter`, as in `infrastructure/odoo/odoo.conf`: `^odoo_ai$`).

## Run it

```powershell
# start/refresh the stack: odoo-db (postgres:16), odoo (odoo:18.0) on 127.0.0.1:8069, DB odoo_ai with demo data
powershell -ExecutionPolicy Bypass -File infrastructure\odoo\bootstrap.ps1
```

Idempotent: creates `odoo_ai` (demo data; base, contacts, product, sale_management, stock, purchase, account, ai_business_integration) only if missing, otherwise updates the addon; then starts Odoo and waits for `/web/login`. First run takes several minutes. Login (TEST ONLY): `admin` / `admin`. Compose project `ai-odoo`; not part of the main `docker-compose.yml`.

```powershell
# addon tests in a throw-away database (odoo_ai is not touched; the DB is dropped afterwards)
powershell -ExecutionPolicy Bypass -File infrastructure\odoo\run-tests.ps1
```

Equivalent raw command (a database named `<tmpdb>` is created and must be dropped by you):

```
docker compose -f infrastructure/docker-compose.odoo.yml run --rm --no-deps odoo --db-filter=.* -d <tmpdb> -i ai_business_integration --test-enable --test-tags /ai_business_integration --stop-after-init
```

Tests never touch the network: `services.ai_client._send` (single network boundary) and `_sleep` are patched. A standalone signing check against the contract: compute `HMAC_SHA256(secret, "{ts}.{request_id}.{METHOD}.{path}.{sha256_hex(body)}")`; the known vector used in the tests is secret `test-secret-do-not-use`, ts `1700000000`, id `11111111-2222-4333-8444-555555555555`, `POST /api/v1/odoo-integration/extractions`, body `{"a":1}` -> `a2d601031964379023e3ec08bcacee9ba3310ce91b465145ba2eebd067302365`.

## Security notes

* Test defaults (`admin/admin`, DB and master passwords in the compose file) are for a local test stack only. Production: strong secrets, HTTPS, per-user API keys instead of passwords, no published DB.
* Signing: HMAC-SHA256 over timestamp, request id, method, path and body hash; 300 s clock tolerance; constant-time comparison; the secret is never logged or written to `ai.execution`.
* Webhook: authenticated only by signature; its payload is not trusted for data, it just triggers a signed GET. Replays are harmless (state machine only acts on pending/processing) and a repeated `X-Request-Id` is answered `duplicate`.
* Background work (cron, webhook) processes each bill with the rights of the user who requested the extraction (falls back to the system user if that user is gone or lost the group).
* Narrow elevated steps (all commented in code): reading the two technical `ir.config_parameter` values; writing `ai.execution` rows (users have no create right); enqueueing outbox rows; cron/system reads of attachments to sync. Business records are never written with elevated rights.
* FastAPI re-checks, with each user's own credentials, access to a document before using synchronised content; ACLs are not copied.
* `ai_generated` on quotations is informational and can be set by any user who can create quotations.

## Known limitations

* Extraction POST is performed inside the user's click (a fast 202, up to 3 attempts / ~10 s worst case with backoff); delivery failures are retried by cron up to 5 times.
* Line amounts are assumed net of tax; tax-included prices are not handled. Tax is matched only by an exact unique percentage.
* Only vendor bills (`in_invoice`); no credit notes, no multi-page review UI beyond the wizard.
* Rounding differences above 0.01 block the confirmation and must be corrected by the user.
* The webhook needs a single selectable database (see above). `X-Odoo-Login` is informational only.
* Sync cron reads whole attachments into memory (max 20 MB each, 50 per run).
* The shared secret is stored in plain text in `ir.config_parameter` (readable by administrators).


## Local employee demo: own products only

Account `odoo.ai.employee.test` is an internal test user with five products named
`AI TEST - Sản phẩm 01` through `05`. The group **Test employee: own products only**
restricts both product templates and variants to `create_uid = user.id`; the
existing multi-company rules still apply. The restriction applies to these two
models, not all Odoo data. Admin is not assigned to the restrictive group.

Login on port 8069 with the private credential file handed over locally, then open
Inventory → Products or Discuss → Odoo AI. Catalog count should be 5 types and
5 variants for this account. Direct reading of another creator's product is denied.

Configuration and test data can be recreated with
`infrastructure/odoo/create_own_products_demo.py`: load it in an Odoo admin shell,
call `setup(env)`, store a newly returned password privately, commit and signal
registry changes/restart Odoo to invalidate other workers' cached permissions.
The script neither prints nor contains a password by itself. No HR module is
installed for this demo; the employee is an internal login account.


## Discuss permissions: Sales roles versus technical ACLs

Odoo Inventory users can inherit the technical `sale.order stock worker` read ACL
on sales orders even when the Sales application/menu is absent. Menu visibility
is not a data-access boundary. Discuss now requires membership of
`sales_team.group_sale_salesman` (also implied by higher Sales roles) for
`search_orders` and `get_order`, in addition to normal ORM ACLs and record rules.
Inventory lookups still require the Inventory role. The stock ACL itself is not
removed, because Odoo can use it for logistics workflows.

Odoo sends an HMAC-signed `allowed_tools` capability list for every model turn.
FastAPI offers only those tools and rejects attempts to call a disabled tool;
Odoo checks the role again before reading any business records. Inventory-only
users therefore cannot query sales amounts through Discuss despite the technical
stock ACL. Sales users continue to see only the orders their record rules allow.

The history context key now includes a policy version and effective group
fingerprint, as well as active/allowed companies. Legacy answers are not resent
to the model after this change, and group changes invalidate the prior history
context (including queued work). Existing messages remain visible to their
original recipients; the fix cannot retract information already read.
