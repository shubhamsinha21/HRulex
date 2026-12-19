from pathlib import Path

from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models import HRDocument, User
from app.services.ingestion import ingest_document


settings = get_settings()
folder = Path(settings.sample_kb_dir)


def main():
    if not folder.is_dir():
        raise FileNotFoundError(f"Sample KB folder not found: {folder}")

    files = sorted(
        path for path in folder.iterdir()
        if path.is_file()
    )

    if not files:
        raise RuntimeError("No sample documents found")

    db = SessionLocal()

    try:
        admin = db.scalar(
            select(User)
            .where(
                User.role == "hr_admin",
                User.is_active.is_(True),
            )
            .order_by(User.id)
        )

        if admin is None:
            raise RuntimeError(
                "No active HR Admin found. Create an admin account first."
            )

        indexed_count = 0
        skipped_count = 0

        for path in files:
            storage_key = f"sample_kb/{path.name}"

            existing = db.scalar(
                select(HRDocument).where(
                    HRDocument.storage_key == storage_key
                )
            )

            if existing:
                if (
                    existing.status == "indexed"
                    and existing.pinecone_namespace == settings.pinecone_namespace
                ):
                    print(f"Already indexed, skipping: {path.name}")
                    skipped_count += 1
                    continue

                raise RuntimeError(
                    f"{path.name} already has a database record "
                    f"with status '{existing.status}'. "
                    "Resolve that record before retrying."
                )

            document = ingest_document(
                db=db,
                path=path,
                uploaded_by=admin.id,
                storage_key=storage_key,
                visibility="company",
            )

            print(
                f"Indexed: {path.name} "
                f"(document ID: {document.id})"
            )
            indexed_count += 1

        print("\nSample knowledge base ingestion complete.")
        print(f"Newly indexed: {indexed_count}")
        print(f"Already indexed: {skipped_count}")
        print(f"Namespace: {settings.pinecone_namespace}")

    finally:
        db.close()


if __name__ == "__main__":
    main()