"""Permission codes and the default role -> permission matrix.

These permissions govern what a user may do in THIS platform (documents, AI features, the
Odoo integration). Business-data permissions (customers, products, stock, orders) belong to
Odoo: they are enforced by Odoo's own ACLs and record rules, using the user's own Odoo
credentials, and are deliberately not modelled here.

Code checks permissions (e.g. "document:upload"), never role names. Adding a new role or
changing what a role may do is then a data change, not a code change.

The matrix below is the baseline seed: `seed_rbac` inserts whatever is missing and never
deletes rows (extra permissions added at runtime survive; removed defaults are restored).
"""

from enum import StrEnum


class PermissionCode(StrEnum):
    USER_READ = "user:read"
    USER_MANAGE = "user:manage"  # create/disable users, assign roles
    ROLE_MANAGE = "role:manage"  # change what a role may do

    DOCUMENT_READ = "document:read"
    DOCUMENT_UPLOAD = "document:upload"
    DOCUMENT_DELETE = "document:delete"
    DOCUMENT_MANAGE = "document:manage"  # see and change ANY document (admin tasks)

    ODOO_USE = "odoo:use"  # talk to Odoo through the gateway with one's own Odoo credentials
    ODOO_MANAGE = "odoo:manage"  # read integration logs of all users

    AI_EXTRACT = "ai:extract"  # document extraction
    AI_CHAT = "ai:chat"  # knowledge assistant and agent
    AI_APPROVE = "ai:approve"  # approve sensitive agent actions
    AI_USAGE_READ = "ai:usage_read"  # see AI usage/cost of all users


P = PermissionCode

ROLE_ADMIN = "admin"
ROLE_MANAGER = "manager"
ROLE_SALES = "sales"
ROLE_WAREHOUSE = "warehouse"
ROLE_EMPLOYEE = "employee"

ROLE_DESCRIPTIONS: dict[str, str] = {
    ROLE_ADMIN: "Full access, including user and role management",
    ROLE_MANAGER: "Runs documents, AI features and the Odoo integration; cannot manage roles",
    ROLE_SALES: "Sales assistant: Odoo, documents, AI extraction and chat",
    ROLE_WAREHOUSE: "Warehouse assistant: Odoo inventory questions and AI chat",
    ROLE_EMPLOYEE: "Read documents and use the knowledge assistant",
}

DEFAULT_ROLE_PERMISSIONS: dict[str, frozenset[PermissionCode]] = {
    ROLE_ADMIN: frozenset(PermissionCode),
    ROLE_MANAGER: frozenset(PermissionCode) - {P.USER_MANAGE, P.ROLE_MANAGE},
    ROLE_SALES: frozenset(
        {
            P.DOCUMENT_READ,
            P.DOCUMENT_UPLOAD,
            P.ODOO_USE,
            P.AI_EXTRACT,
            P.AI_CHAT,
            P.AI_APPROVE,
        }
    ),
    ROLE_WAREHOUSE: frozenset({P.DOCUMENT_READ, P.ODOO_USE, P.AI_CHAT, P.AI_APPROVE}),
    ROLE_EMPLOYEE: frozenset({P.DOCUMENT_READ, P.AI_CHAT}),
}
