
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from getpass import getpass
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models import User
from app.services.security import hash_password


def main():
    """Reset an existing HR Admin or create one if missing."""
    email = input("Admin email: ").strip().lower()
    full_name = input("Admin full name: ").strip()

    password = getpass("New admin password (minimum 12 characters): ")
    confirm_password = getpass("Confirm password: ")

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    with SessionLocal() as db:
        admin = db.scalar(select(User).where(User.email == email))

        if admin:
            admin.full_name = full_name
            admin.password_hash = hash_password(password)
            admin.role = "hr_admin"
            admin.department = None
            admin.is_active = True
            message = "HR Admin updated successfully"
        else:
            admin = User(
                email=email,
                full_name=full_name,
                password_hash=hash_password(password),
                role="hr_admin",
                department=None,
                is_active=True,
            )
            db.add(admin)
            message = "HR Admin created successfully"

        db.commit()
        print(f"{message}: {email}")


if __name__ == "__main__":
    main()
