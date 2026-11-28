from abc import ABC, abstractmethod
from pathlib import Path
import uuid

from app.core.config import get_settings


class StorageProvider(ABC):
    """Abstract private storage provider (local disk now, S3/Supabase later)."""

    @abstractmethod
    def save_bytes(self, data: bytes, extension: str) -> str:
        """Persist bytes and return an opaque storage_key."""

    @abstractmethod
    def read_bytes(self, storage_key: str) -> bytes:
        """Read bytes for an authorized request."""

    @abstractmethod
    def delete(self, storage_key: str) -> None:
        """Remove file if it exists."""

    @abstractmethod
    def resolve_local_path(self, storage_key: str) -> Path:
        """Resolve safe local path (local provider only)."""


class LocalStorageProvider(StorageProvider):
    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = (base_dir or get_settings().resolved_storage_path).resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _safe_path(self, storage_key: str) -> Path:
        # Enforce single safe filename without directory traversal
        clean_key = Path(storage_key).name
        if clean_key != storage_key or not clean_key:
            raise ValueError("Invalid storage key")
        resolved = (self.base_dir / clean_key).resolve()
        if resolved.parent != self.base_dir:
            raise ValueError("Path traversal blocked")
        return resolved

    def save_bytes(self, data: bytes, extension: str) -> str:
        ext = extension.lower().lstrip(".")
        if ext not in {"pdf", "jpg", "jpeg", "png"}:
            raise ValueError(f"Unsupported extension: {ext}")
        storage_key = f"{uuid.uuid4().hex}.{ext}"
        path = self._safe_path(storage_key)
        path.write_bytes(data)
        return storage_key

    def read_bytes(self, storage_key: str) -> bytes:
        path = self._safe_path(storage_key)
        if not path.exists():
            raise FileNotFoundError(f"Stored file missing: {storage_key}")
        return path.read_bytes()

    def delete(self, storage_key: str) -> None:
        try:
            path = self._safe_path(storage_key)
            if path.exists():
                path.unlink()
        except ValueError:
            pass

    def resolve_local_path(self, storage_key: str) -> Path:
        return self._safe_path(storage_key)


def get_storage_provider() -> StorageProvider:
    return LocalStorageProvider()
