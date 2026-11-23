import io
import uuid
from abc import ABC, abstractmethod
from functools import lru_cache
from pathlib import Path

from app.config.settings import get_settings

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"


class StorageService(ABC):
    @abstractmethod
    def upload_image(self, file_bytes: bytes, filename: str, folder: str) -> str:
        """Upload an image and return its publicly accessible URL."""


class LocalStorageService(StorageService):
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")

    def upload_image(self, file_bytes: bytes, filename: str, folder: str) -> str:
        extension = Path(filename or "").suffix or ".jpg"
        new_filename = f"{uuid.uuid4()}{extension}"
        folder_path = UPLOAD_DIR / folder
        folder_path.mkdir(parents=True, exist_ok=True)

        destination = folder_path / new_filename
        destination.write_bytes(file_bytes)

        return f"{self.base_url}/uploads/{folder}/{new_filename}"


class CloudinaryStorageService(StorageService):
    def __init__(self, cloud_name: str, api_key: str, api_secret: str):
        import cloudinary

        cloudinary.config(cloud_name=cloud_name, api_key=api_key, api_secret=api_secret, secure=True)

    def upload_image(self, file_bytes: bytes, filename: str, folder: str) -> str:
        import cloudinary.uploader

        result = cloudinary.uploader.upload(
            io.BytesIO(file_bytes),
            folder=f"civiclens/{folder}",
            resource_type="image",
        )
        return result["secure_url"]


@lru_cache
def get_storage_service() -> StorageService:
    settings = get_settings()
    if settings.storage_provider == "cloudinary":
        return CloudinaryStorageService(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret,
        )
    return LocalStorageService()
