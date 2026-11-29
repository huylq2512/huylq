import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from fastapi.responses import FileResponse, Response

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.rag.service import IndexingService
from app.api.dependencies import (
    get_app_settings,
    get_document_service,
    get_session,
    require_permission,
)
from app.config import Settings
from app.core.exceptions import PayloadTooLargeError
from app.core.permissions import PermissionCode
from app.modules.documents.schemas import (
    DocumentList,
    DocumentRead,
    UpdateDocumentRequest,
)
from app.modules.documents.service import DocumentService
from app.modules.users.models import User

router = APIRouter(prefix="/documents", tags=["documents"])

_CHUNK = 1024 * 1024


async def read_limited(upload: UploadFile, max_bytes: int) -> bytes:
    """Read an upload in chunks and stop as soon as it exceeds the limit (no memory bomb)."""
    data = bytearray()
    while chunk := await upload.read(_CHUNK):
        data.extend(chunk)
        if len(data) > max_bytes:
            raise PayloadTooLargeError(f"File is larger than {max_bytes} bytes")
    return bytes(data)


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: Annotated[UploadFile, File()],
    category: Annotated[str | None, Form(max_length=50)] = None,
    visibility: Annotated[str, Form()] = "private",
    user: User = Depends(require_permission(PermissionCode.DOCUMENT_UPLOAD)),
    service: DocumentService = Depends(get_document_service),
    settings: Settings = Depends(get_app_settings),
):
    data = await read_limited(file, settings.max_upload_bytes)
    document = await service.upload(user, file.filename, data, category, visibility)
    return DocumentRead.from_document(document)


@router.get("", response_model=DocumentList)
async def list_documents(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    category: str | None = Query(None, max_length=50),
    user: User = Depends(require_permission(PermissionCode.DOCUMENT_READ)),
    service: DocumentService = Depends(get_document_service),
):
    documents, total = await service.list(user, limit, offset, category)
    return DocumentList(
        items=[DocumentRead.from_document(d) for d in documents],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{document_id}", response_model=DocumentRead)
async def get_document(
    document_id: uuid.UUID,
    user: User = Depends(require_permission(PermissionCode.DOCUMENT_READ)),
    service: DocumentService = Depends(get_document_service),
):
    return DocumentRead.from_document(await service.get(user, document_id))


@router.get("/{document_id}/download")
async def download_document(
    document_id: uuid.UUID,
    user: User = Depends(require_permission(PermissionCode.DOCUMENT_READ)),
    service: DocumentService = Depends(get_document_service),
):
    document = await service.get(user, document_id)
    return FileResponse(
        service.file_path(document),
        media_type=document.mime_type,
        filename=document.original_filename,
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.patch("/{document_id}", response_model=DocumentRead)
async def update_document(
    document_id: uuid.UUID,
    data: UpdateDocumentRequest,
    user: User = Depends(require_permission(PermissionCode.DOCUMENT_UPLOAD)),
    service: DocumentService = Depends(get_document_service),
):
    return DocumentRead.from_document(await service.update(user, document_id, data))


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: uuid.UUID,
    user: User = Depends(require_permission(PermissionCode.DOCUMENT_DELETE)),
    service: DocumentService = Depends(get_document_service),
    session: AsyncSession = Depends(get_session),
) -> Response:
    await service.delete(user, document_id)
    # Drop the document's passages too. Retrieval already ignores soft-deleted documents, so a
    # failure here cannot leak content; this is hygiene (no orphaned embeddings).
    await IndexingService.remove_chunks(session, document_id)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
