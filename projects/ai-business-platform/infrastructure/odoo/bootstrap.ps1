<#
.SYNOPSIS
  One-command, idempotent bootstrap of the Odoo 18 test stack (project "ai-odoo").
.DESCRIPTION
  1. starts odoo-db (PostgreSQL 16) and waits until healthy
  2. initialises database "odoo_ai" (demo data) if missing, otherwise installs/updates the addon
  3. starts the odoo service on http://127.0.0.1:8069 and waits for the login page
  Login (TEST ONLY): admin / admin. Production must use strong secrets and API keys.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File infrastructure\odoo\bootstrap.ps1
  $env:ODOO_INTEGRATION_SHARED_SECRET = 'my-test-secret'; .\bootstrap.ps1   # also stores the shared secret
#>
$ErrorActionPreference = 'Stop'
$dockerBin = 'C:\Program Files\Docker\Docker\resources\bin'
if (-not (Get-Command docker -ErrorAction SilentlyContinue) -and (Test-Path $dockerBin)) { $env:Path += ";$dockerBin" }

$compose = Join-Path $PSScriptRoot '..\docker-compose.odoo.yml' | Resolve-Path
function Invoke-Compose { & docker compose -f $compose @args; if ($LASTEXITCODE -ne 0) { throw "docker compose $args failed ($LASTEXITCODE)" } }

Write-Host '== starting odoo-db'
Invoke-Compose up -d --wait odoo-db

Write-Host '== database / addon bootstrap (long on first run)'
Invoke-Compose run --rm --no-deps -T --entrypoint /bin/bash odoo /opt/ai-odoo/init-db.sh

Write-Host '== starting odoo'
Invoke-Compose up -d odoo

Write-Host '== waiting for http://127.0.0.1:8069/web/login'
$ok = $false
foreach ($i in 1..60) {
    try { if ((Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8069/web/login' -TimeoutSec 5).StatusCode -eq 200) { $ok = $true; break } } catch { }
    Start-Sleep -Seconds 3
}
if (-not $ok) { throw 'Odoo did not answer on /web/login in time' }
Write-Host 'Odoo is up: http://127.0.0.1:8069  db=odoo_ai  login=admin  password=admin (TEST ONLY)'
