import uuid

from sqlalchemy import ColumnElement, and_, exists, func, or_, select, true
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.documents.models import Document, document_roles
from app.modules.users.models import User


def visible_to(user: User, can_manage_all: bool) -> ColumnElement[bool]:
    """SQL condition: documents this user is allowed to see.

    Used by every query that returns documents (list, get, and later RAG retrieval), so the
    rule lives in exactly one place and is applied by the database BEFORE rows are returned.
    Documents synchronised from Odoo have no owner and are not visible here: their access is
    decided by Odoo at query time.
    """
    live = Document.deleted_at.is_(None)
    if can_manage_all:
        return live
    role_ids = [role.id for role in user.roles]
    shared_with_my_role = and_(
        Document.visibility == "role",
        exists().where(
            document_roles.c.document_id == Document.id,
            document_roles.c.role_id.in_(role_ids) if role_ids else ~true(),
        ),
    )
    return and_(
        live,
        Document.source == "local",
        or_(Document.owner_id == user.id, Document.visibility == "company", shared_with_my_role),
    )


class DocumentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def add(self, document: Document) -> None:
        self._session.add(document)

    async def get_visible(
        self, document_id: uuid.UUID, user: User, can_manage_all: bool
    ) -> Document | None:
        stmt = select(Document).where(Document.id == document_id, visible_to(user, can_manage_all))
        return (await self._session.execute(stmt)).scalar_one_or_none()

    async def find_live_duplicate(self, owner_id: uuid.UUID, sha256: str) -> Document | None:
        stmt = select(Document).where(
            Document.owner_id == owner_id,
            Document.sha256 == sha256,
            Document.deleted_at.is_(None),
        )
        return (await self._session.execute(stmt)).scalar_one_or_none()

    async def list_visible(
        self,
        user: User,
        can_manage_all: bool,
        limit: int,
        offset: int,
        category: str | None = None,
    ) -> tuple[list[Document], int]:
        condition = visible_to(user, can_manage_all)
        if category:
            condition = and_(condition, Document.category == category)
        total = await self._session.scalar(select(func.count()).select_from(Document).where(condition))
        stmt = (
            select(Document)
            .where(condition)
            .order_by(Document.created_at.desc(), Document.id)
            .limit(limit)
            .offset(offset)
        )
        return list((await self._session.execute(stmt)).scalars()), total or 0
