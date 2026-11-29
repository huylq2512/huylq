# Deployment (Docker, Linux server)

Two compose stacks that you start independently:

| Stack | File | Services |
|---|---|---|
| Platform | `infrastructure/docker-compose.yml` | `db` (PostgreSQL + pgvector), `redis`, `backend` (FastAPI) |
| Odoo (test/demo) | `infrastructure/docker-compose.odoo.yml` | `odoo-db`, `odoo` (Odoo 18 + the `ai_business_integration` addon) |

In production Odoo is usually your existing instance: install the addon there (see `docs/odoo-addon.md`)
and point the platform at it with `ODOO_URL` / `ODOO_DB`. The Odoo stack here is for development and tests.

## 1. Prerequisites
Linux host with Docker Engine + Compose v2, a DNS name, and a reverse proxy that terminates HTTPS.

## 2. Configuration (`.env`, never committed)
```bash
cp .env.example .env
python3 -c "import secrets; print(secrets.token_urlsafe(48))"          # SECRET_KEY (>= 32 chars)
python3 -c "import secrets; print(secrets.token_hex(16))"              # POSTGRES_PASSWORD (URL-safe)
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"  # CREDENTIAL_ENCRYPTION_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(32))"          # ODOO_INTEGRATION_SHARED_SECRET
```
Set `APP_ENV=production` (hides Swagger), `DATABASE_URL` consistent with `POSTGRES_*`, `PUBLIC_BASE_URL=https://api.example.com`,
`MCP_ALLOWED_HOSTS=["api.example.com"]`, `AI_PROVIDER=openai` + `OPENAI_API_KEY`, and the Odoo variables.
Keep `CREDENTIAL_ENCRYPTION_KEY` safe: if it is lost, users must re-link their Odoo accounts.

## 3. Start
```bash
docker compose --env-file .env -f infrastructure/docker-compose.yml up -d --build
docker compose --env-file .env -f infrastructure/docker-compose.yml exec backend \
  python -m app.modules.users.create_admin --email admin@example.com --full-name "Admin"
```
The `backend` container applies migrations and the idempotent RBAC seed on every start, then serves on `127.0.0.1:8000`.
Health: `GET /health` (liveness), `GET /health/ready` (database + Redis).

## 4. HTTPS reverse proxy (example: Caddy)
```
api.example.com {
    reverse_proxy 127.0.0.1:8000
}
```
Do not publish PostgreSQL or Redis ports to the internet (the compose file binds them to `127.0.0.1`). Odoo must be able to
reach `https://api.example.com` (the addon's `api_base_url`) and the platform must be able to reach Odoo.

## 5. Connect Odoo
1. Install the addon (`docs/odoo-addon.md`), set `api_base_url`, `shared_secret` (same value as `ODOO_INTEGRATION_SHARED_SECRET`),
   `callback_base_url`, and `sync_models` in Odoo's AI Integration settings.
2. If the platform runs in Docker and Odoo is reached via `host.docker.internal`, list that origin in
   `ODOO_CALLBACK_ALLOWED_ORIGINS` (webhook targets outside this allow-list are refused: SSRF guard).
3. Each user links their own Odoo account: `PUT /api/v1/integrations/odoo/credentials` with their Odoo login and an Odoo API key
   (Odoo > My Profile > Account Security > New API Key). Calls then run with that user's Odoo rights.

## 6. Operations
- **Logs**: JSON on stdout with `request_id`; `docker compose ... logs -f backend`.
- **Backups**: `pg_dump` of the `db` service (documents' metadata, chunks, logs, encrypted credentials) and the `appstorage` volume (uploaded files).
- **Upgrade**: `git pull && docker compose ... up -d --build backend` (migrations run on start). One instance only; with several replicas run migrations as a one-off job first.
- **Scaling notes**: uvicorn runs one worker per container. Extraction/indexing run as in-process background tasks and are re-queued after a restart; with several replicas the same job could be picked twice (results are idempotent), and moving them to Celery workers is the next step for real scale-out. Argon2 password hashing is CPU-heavy by design (~75 ms), so login throughput is bounded by CPU cores.
- **Key rotation**: JWT `SECRET_KEY` rotation logs everyone out; `ODOO_INTEGRATION_SHARED_SECRET` must be changed on both sides at once.

## 7. Verify a deployment
```bash
curl -fsS https://api.example.com/health/ready
curl -s -o /dev/null -w "%{http_code}\n" -X POST https://api.example.com/mcp/   # expect 401 without a token
```
