
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile

import boto3

from app.core.config import get_settings

settings = get_settings()


@lru_cache
def get_spaces_client():
    """Create a cached DigitalOcean Spaces client."""
    if not all([
        settings.spaces_region,
        settings.spaces_bucket,
        settings.spaces_endpoint,
        settings.spaces_access_key,
        settings.spaces_secret_key,
    ]):
        raise ValueError("DigitalOcean Spaces configuration is incomplete.")

    return boto3.client(
        "s3",
        region_name=settings.spaces_region,
        endpoint_url=settings.spaces_endpoint,
        aws_access_key_id=settings.spaces_access_key,
        aws_secret_access_key=settings.spaces_secret_key,
    )


def store_upload(contents: bytes, storage_key: str, content_type: str) -> Path:
    """Store an uploaded file locally or in DigitalOcean Spaces."""
    backend = settings.storage_backend.lower()

    if backend == "local":
        file_path = Path(settings.upload_dir) / Path(storage_key).name
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(contents)
        return file_path

    if backend == "spaces":
        get_spaces_client().put_object(
            Bucket=settings.spaces_bucket,
            Key=storage_key,
            Body=contents,
            ContentType=content_type,
        )

        with NamedTemporaryFile(
            suffix=Path(storage_key).suffix,
            delete=False,
        ) as temp_file:
            temp_file.write(contents)
            return Path(temp_file.name)

    raise ValueError(f"Unsupported storage backend: {backend}")


def cleanup_temp_file(path: Path) -> None:
    """Remove temporary files created for cloud ingestion."""
    if settings.storage_backend.lower() == "spaces":
        path.unlink(missing_ok=True)
