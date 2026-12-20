
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile

import boto3
from botocore.config import Config

from app.core.config import get_settings

settings = get_settings()


@lru_cache
def get_s3_client():
    """Create a cached S3-compatible storage client."""
    if not all([
        settings.s3_region,
        settings.s3_bucket,
        settings.s3_endpoint,
        settings.s3_access_key,
        settings.s3_secret_key,
    ]):
        raise ValueError("S3 storage configuration is incomplete.")

    return boto3.client(
        "s3",
        region_name=settings.s3_region,
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        config=Config(s3={"addressing_style": "path"}),
    )


def store_upload(contents: bytes, storage_key: str, content_type: str) -> Path:
    """Store uploaded files locally or in S3-compatible storage."""
    backend = settings.storage_backend.lower()

    if backend == "local":
        file_path = Path(settings.upload_dir) / Path(storage_key).name
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(contents)
        return file_path

    if backend == "s3":
        get_s3_client().put_object(
            Bucket=settings.s3_bucket,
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
    if settings.storage_backend.lower() == "s3":
        path.unlink(missing_ok=True)
