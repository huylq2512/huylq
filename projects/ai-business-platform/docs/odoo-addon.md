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

Settings > AI Integration (administrators), or `ir.config_parameter`:

| Key | Meaning |
|---|---|
| `ai_business_integration.api_base_url` | FastAPI origin, e.g. `http://host.docker.internal:8000`. `/api/v1/odoo-integration` is appended if missing. |
| `ai_business_integration.shared_secret` | HMAC secret (same as FastAPI `ODOO_INTEGRATION_SHARED_SECRET`). No default; without it every call fails with a clear message. |
| `ai_business_integration.callback_base_url` | URL of Odoo as seen by FastAPI (e.g. `http://host.docker.internal:8069`). Empty = no `callback_url` is sent, polling only. |
| `ai_business_integration.sync_models` | Comma separated models whose attachments are synchronised. Empty (default) = nothing. |

Set the secret without the UI: `ODOO_INTEGRATION_SHARED_SECRET=... infrastructure\odoo\bootstrap.ps1` (stored on bootstrap, value not printed).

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
