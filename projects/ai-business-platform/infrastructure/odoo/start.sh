#!/bin/bash
# Container entrypoint: builds a runtime config (DB credentials and master password come from
# the environment, so no secret is stored in odoo.conf) and starts Odoo with any extra arguments.
set -euo pipefail
CONF=/tmp/odoo-runtime.conf
cp /etc/odoo/odoo.conf "${CONF}"
{
    echo "db_host = ${HOST}"
    echo "db_user = ${USER}"
    echo "db_password = ${PASSWORD}"
    echo "admin_passwd = ${ODOO_MASTER_PASSWORD:-master_test_pw}"
} >> "${CONF}"
exec odoo -c "${CONF}" "$@"
