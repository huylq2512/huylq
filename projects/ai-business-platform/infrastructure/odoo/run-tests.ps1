<#
.SYNOPSIS  Runs the addon tests in a THROW-AWAY database (odoo_ai is not touched).
.EXAMPLE   powershell -ExecutionPolicy Bypass -File infrastructure\odoo\run-tests.ps1
#>
$dockerBin = 'C:\Program Files\Docker\Docker\resources\bin'
if (-not (Get-Command docker -ErrorAction SilentlyContinue) -and (Test-Path $dockerBin)) { $env:Path += ";$dockerBin" }
$compose = (Join-Path $PSScriptRoot '..\docker-compose.odoo.yml' | Resolve-Path).Path
$log = Join-Path $PSScriptRoot 'last-test-run.log'
$tmp = 'odoo_ai_test_' + (Get-Date -Format 'yyyyMMddHHmmss')
docker compose -f $compose up -d --wait odoo-db | Out-Null
# cmd.exe redirection keeps Odoo's stderr log lines in the file without PowerShell turning them into errors
cmd /c "docker compose -f `"$compose`" run --rm --no-deps -T odoo --db-filter=.* -d $tmp -i ai_business_integration --test-enable --test-tags /ai_business_integration --stop-after-init > `"$log`" 2>&1"
$code = $LASTEXITCODE
docker compose -f $compose exec -T odoo-db psql -U odoo -d postgres -c "DROP DATABASE IF EXISTS `"$tmp`"" | Out-Null
Get-Content $log | Select-String -Pattern 'ERROR|FAIL|tests in|Ran |WARNING' | Select-Object -Last 40
Write-Host "exit code: $code (full log: $log)"
exit $code
