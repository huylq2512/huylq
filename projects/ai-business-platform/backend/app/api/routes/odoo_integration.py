import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, Query, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_odoo_credential_service, get_session, require_permission
from app.core.exceptions import ForbiddenError
from app.core.permissions import PermissionCode
from app.integrations.odoo.credentials import OdooCredentialService, list_logs
from app.modules.users.models import User

router = APIRouter(prefix="/integrations/odoo", tags=["odoo-integration"])


class LinkRequest(BaseModel):
    login: str = Field(min_length=1, max_length=255)
    # Password or (recommended) an Odoo API key created by the user in their Odoo profile.
    secret: str = Field(min_length=1, max_length=512)


class LinkStatus(BaseModel):
    linked: bool
    login: str | None = None
    odoo_uid: int | None = None


class LogRead(BaseModel):
    id: uuid.UUID
    direction: str
    operation: str
    correlation_id: str
    user_id: uuid.UUID | None
    odoo_login: str | None
    status: str
    http_status: int | None
    error_code: str | None
    error_message: str | None
    duration_ms: int
    attempts: int
    created_at: datetime

    model_config = {"from_attributes": True}


@router.put("/credentials", response_model=LinkStatus)
async def link_account(
    data: LinkRequest,
    user: User = Depends(require_permission(PermissionCode.ODOO_USE)),
    service: OdooCredentialService = Depends(get_odoo_credential_service),
):
    """Link the caller's Odoo account. Credentials are verified against Odoo, then stored encrypted."""
    row = await service.link(user.id, data.login, data.secret)
    return LinkStatus(linked=True, login=row.odoo_login, odoo_uid=row.odoo_uid)


@router.get("/credentials", response_model=LinkStatus)
async def link_status(
    user: User = Depends(require_permission(PermissionCode.ODOO_USE)),
    service: OdooCredentialService = Depends(get_odoo_credential_service),
):
    row = await service.get(user.id)
    if row is None:
        return LinkStatus(linked=False)
    return LinkStatus(linked=True, login=row.odoo_login, odoo_uid=row.odoo_uid)


@router.delete("/credentials", status_code=status.HTTP_204_NO_CONTENT)
async def unlink_account(
    user: User = Depends(require_permission(PermissionCode.ODOO_USE)),
    service: OdooCredentialService = Depends(get_odoo_credential_service),
) -> Response:
    await service.unlink(user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/ping", response_model=LinkStatus)
async def ping(
    user: User = Depends(require_permission(PermissionCode.ODOO_USE)),
    service: OdooCredentialService = Depends(get_odoo_credential_service),
):
    """Connectivity test: authenticate to Odoo with the caller's stored credentials."""
    creds = await service.verify(user.id)
    return LinkStatus(linked=True, login=creds.login, odoo_uid=creds.uid)


@router.get("/logs", response_model=list[LogRead])
async def integration_logs(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    everyone: bool = Query(False, description="All users' logs; needs odoo:manage"),
    user: User = Depends(require_permission(PermissionCode.ODOO_USE)),
    session: AsyncSession = Depends(get_session),
):
    if everyone and PermissionCode.ODOO_MANAGE.value not in user.permission_codes:
        raise ForbiddenError("You do not have permission to see other users' logs")
    return await list_logs(session, None if everyone else user.id, limit, offset)
