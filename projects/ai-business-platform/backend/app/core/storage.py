"""File storage behind a tiny interface (local disk today; S3/MinIO could replace it)."""

import asyncio
import uuid
from datetime import UTC, datetime
from pathlib import Path


class LocalFileStorage:
    """Stores files under `root` using generated names only.

    The user-supplied filename never becomes part of a path (stored separately as metadata),
    which removes path-traversal and name-collision problems by construction.
    """

    def __init__(self, root: Path) -> None:
        self._root = Path(root).resolve()

    async def save(self, data: bytes, suffix: str) -> str:
        """Write bytes, return the path relative to the storage root."""
        today = datetime.now(UTC)
        relative = Path(f"{today:%Y}") / f"{today:%m}" / f"{uuid.uuid4().hex}{suffix}"
        target = self._root / relative
        await asyncio.to_thread(self._write, target, data)
        return relative.as_posix()

    def resolve(self, relative_path: str) -> Path:
        """Absolute path for a stored file; refuses anything outside the root."""
        path = (self._root / relative_path).resolve()
        if not path.is_relative_to(self._root):
            raise ValueError("path escapes the storage root")
        return path

    async def read(self, relative_path: str) -> bytes:
        return await asyncio.to_thread(self.resolve(relative_path).read_bytes)

    async def delete(self, relative_path: str) -> None:
        await asyncio.to_thread(self.resolve(relative_path).unlink, True)

    @staticmethod
    def _write(target: Path, data: bytes) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
