"""Upload validation: extension whitelist + content sniffing.

The client-supplied Content-Type is never trusted. The server derives the MIME type from the
extension and then checks that the bytes really look like that format (magic numbers), so a
renamed executable or HTML file is rejected.
"""

import io
import zipfile
from collections.abc import Callable
from pathlib import PurePath

from app.core.exceptions import BadRequestError, UnsupportedMediaTypeError


def _is_pdf(data: bytes) -> bool:
    return data.startswith(b"%PDF-")


def _is_png(data: bytes) -> bool:
    return data.startswith(b"\x89PNG\r\n\x1a\n")


def _is_jpeg(data: bytes) -> bool:
    return data.startswith(b"\xff\xd8\xff")


def _is_docx(data: bytes) -> bool:
    if not data.startswith(b"PK\x03\x04"):
        return False
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = set(archive.namelist())
    except zipfile.BadZipFile:
        return False
    return "[Content_Types].xml" in names and any(n.startswith("word/") for n in names)


def _is_text(data: bytes) -> bool:
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

_ALLOWED: dict[str, tuple[str, Callable[[bytes], bool]]] = {
    ".pdf": ("application/pdf", _is_pdf),
    ".png": ("image/png", _is_png),
    ".jpg": ("image/jpeg", _is_jpeg),
    ".jpeg": ("image/jpeg", _is_jpeg),
    ".docx": (DOCX_MIME, _is_docx),
    ".txt": ("text/plain", _is_text),
}

ALLOWED_EXTENSIONS = tuple(sorted(_ALLOWED))


def clean_filename(filename: str | None) -> str:
    """Basename only, no control characters, bounded length."""
    # Normalise Windows separators before taking the basename.
    name = PurePath((filename or "").replace("\\", "/")).name.strip()
    name = "".join(ch for ch in name if ch.isprintable())
    if not name or name in {".", ".."}:
        raise BadRequestError("A file name is required")
    return name[:255]


def validate_upload(filename: str | None, data: bytes) -> tuple[str, str, str]:
    """Return (clean_name, mime_type, suffix) or raise.

    Raises UnsupportedMediaTypeError for an unknown extension or content that does not match
    the extension, and BadRequestError for an empty file.
    """
    name = clean_filename(filename)
    suffix = PurePath(name).suffix.lower()
    if suffix not in _ALLOWED:
        raise UnsupportedMediaTypeError(
            "Unsupported file type", details={"allowed": list(ALLOWED_EXTENSIONS)}
        )
    if not data:
        raise BadRequestError("The file is empty")
    mime, matches = _ALLOWED[suffix]
    if not matches(data):
        raise UnsupportedMediaTypeError("File content does not match its extension")
    return name, mime, suffix
