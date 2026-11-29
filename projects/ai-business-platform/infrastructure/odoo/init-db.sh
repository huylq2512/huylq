#!/bin/bash
# Idempotent database bootstrap, executed INSIDE the odoo container:
#   - database missing  -> create it with demo data and install the modules
#   - database present  -> install the addon if missing, otherwise update it
# Optionally stores ai_business_integration.shared_secret / api_base_url.
set -euo pipefail

DB="${ODOO_DB:-odoo_ai}"
MODULES="${ODOO_MODULES:-base,contacts,product,sale_management,stock,purchase,account,ai_business_integration}"
ADDON="ai_business_integration"
export PGPASSWORD="${PASSWORD}"
PSQL=(psql -h "${HOST}" -U "${USER}" -tA)
ODOO=(odoo -c /etc/odoo/odoo.conf --db_host "${HOST}" --db_user "${USER}" --db_password "${PASSWORD}" --stop-after-init)

exists=$("${PSQL[@]}" -d postgres -c "SELECT 1 FROM pg_database WHERE datname='${DB}'" || true)
if [ -z "${exists}" ]; then
    echo ">> database ${DB} missing: initialising with demo data (this takes several minutes)"
    "${ODOO[@]}" -d "${DB}" -i "${MODULES}"
else
    state=$("${PSQL[@]}" -d "${DB}" -c "SELECT state FROM ir_module_module WHERE name='${ADDON}'" || true)
    if [ "${state}" = "installed" ]; then
        echo ">> ${ADDON} installed: updating"
        "${ODOO[@]}" -d "${DB}" -u "${ADDON}"
    else
        echo ">> ${ADDON} state='${state}': installing"
        "${ODOO[@]}" -d "${DB}" -i "${ADDON}"
    fi
fi

if [ -n "${ODOO_INTEGRATION_SHARED_SECRET:-}" ]; then
    echo ">> storing shared secret from environment (value not printed)"
    odoo shell -c /etc/odoo/odoo.conf --db_host "${HOST}" --db_user "${USER}" --db_password "${PASSWORD}" -d "${DB}" --no-http >/dev/null <<'PY'
import os
env['ir.config_parameter'].sudo().set_param('ai_business_integration.shared_secret', os.environ['ODOO_INTEGRATION_SHARED_SECRET'])
env.cr.commit()
PY
fi
echo ">> done"
