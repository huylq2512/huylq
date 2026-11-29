import hashlib
import logging
import uuid
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    PayloadTooLargeError,
)
from app.core.permissions import PermissionCode
from app.core.storage import LocalFileStorage
from app.modules.auth.repository import RoleRepository
from app.modules.documents.models import Document
from app.modules.documents.repository import DocumentRepository
from app.modules.documents.schemas import UpdateDocumentRequest
from app.modules.documents.validation import validate_upload
from app.modules.users.models import User

logger = logging.getLogger(__name__)


class DocumentService:
    def __init__(
        self, session: AsyncSession, storage: LocalFileStorage, max_upload_bytes: int
    ) -> None:
        self._session = session
        self._storage = storage
        self._max_bytes = max_upload_bytes
        self._docs = DocumentRepository(session)
        self._roles = RoleRepository(session)

    @staticmethod
    def _can_manage_all(user: User) -> bool:
        return PermissionCode.DOCUMENT_MANAGE.value in user.permission_codes

    async def upload(
        self, user: User, filename: str | None, data: bytes, category: str | None, visibility: str
    ) -> Document:
        if len(data) > self._max_bytes:
            raise PayloadTooLargeError(f"File is larger than {self._max_bytes} bytes")
        if visibility not in ("private", "company"):
            raise BadRequestError("Upload visibility must be 'private' or 'company'")
        name, mime, suffix = validate_upload(filename, data)

        digest = hashlib.sha256(data).hexdigest()
        existing = await self._docs.find_live_duplicate(user.id, digest)
        if existing:
            raise ConflictError(
                "You already uploaded this file", details={"document_id": str(existing.id)}
            )

        storage_path = await self._storage.save(data, suffix)
        document = Document(
            owner_id=user.id,
            original_filename=name,
            mime_type=mime,
            size_bytes=len(data),
            sha256=digest,
            storage_path=storage_path,
            category=category,
            visibility=visibility,
            roles=[],  # initialise the collection: an unloaded one would lazy-load (IO) on access
        )
        self._docs.add(document)
        try:
            await self._session.commit()
        except IntegrityError:
            # Concurrent identical upload won the race on the unique index.
            await self._session.rollback()
            await self._storage.delete(storage_path)
            raise ConflictError("You already uploaded this file") from None
        logger.info(
            "document_uploaded",
            extra={"document_id": str(document.id), "user_id": str(user.id), "size": len(data)},
        )
        return document

    async def get(self, user: User, document_id: uuid.UUID) -> Document:
        # "Not visible" and "does not exist" are deliberately indistinguishable (404).
        document = await self._docs.get_visible(document_id, user, self._can_manage_all(user))
        if document is None:
            raise NotFoundError("Document not found")
        return document

    async def list(
        self, user: User, limit: int, offset: int, category: str | None
    ) -> tuple[list[Document], int]:
        return await self._docs.list_visible(
            user, self._can_manage_all(user), limit, offset, category
        )

    def file_path(self, document: Document) -> Path:
        return self._storage.resolve(document.storage_path)

    def _require_owner_or_manager(self, user: User, document: Document, action: str) -> None:
        if document.owner_id != user.id and not self._can_manage_all(user):
            raise ForbiddenError(f"Only the owner can {action} this document")

    async def update(self, user: User, document_id: uuid.UUID, data: UpdateDocumentRequest) -> Document:
        document = await self.get(user, document_id)
        self._require_owner_or_manager(user, document, "change")

        fields = data.model_fields_set
        if "category" in fields:
            document.category = data.category
        new_visibility = data.visibility if "visibility" in fields and data.visibility else document.visibility
        document.visibility = new_visibility

        if new_visibility == "role":
            role_names = data.roles if "roles" in fields and data.roles is not None else [r.name for r in document.roles]
            if not role_names:
                raise BadRequestError("Visibility 'role' needs at least one role")
            roles = await self._roles.get_by_names(set(role_names))
            unknown = set(role_names) - {r.name for r in roles}
            if unknown:
                raise BadRequestError("Unknown role(s)", details={"unknown_roles": sorted(unknown)})
            document.roles = roles
        else:
            document.roles = []  # roles only make sense for 'role' visibility

        await self._session.commit()
        return document

    async def delete(self, user: User, document_id: uuid.UUID) -> None:
        """The `document:delete` permission is checked by the route; ownership here."""
        document = await self.get(user, document_id)
        self._require_owner_or_manager(user, document, "delete")
        document.deleted_at = datetime.now(UTC)  # soft delete: keeps history and audit trail
        await self._session.commit()
        logger.info("document_deleted", extra={"document_id": str(document.id), "user_id": str(user.id)})
