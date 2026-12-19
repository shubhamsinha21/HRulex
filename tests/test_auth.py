import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from datetime import datetime, timedelta, timezone

from app.core.config import get_settings
from app.models import Invitation, UserSession
from app.services.security import hash_token

settings = get_settings()


def test_login_and_get_current_user(client, employee_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "employee@test.com",
            "password": "EmployeePass123!",
        },
    )

    assert response.status_code == 200
    assert settings.session_cookie_name in response.cookies

    response = client.get("/api/auth/me")

    assert response.status_code == 200
    assert response.json()["email"] == "employee@test.com"


def test_login_rejects_invalid_password(client, employee_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "employee@test.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_logout_revokes_session(client, employee_user, db_session):
    client.post(
        "/api/auth/login",
        json={
            "email": "employee@test.com",
            "password": "EmployeePass123!",
        },
    )

    token = client.cookies.get(settings.session_cookie_name)
    assert token

    response = client.post("/api/auth/logout")
    assert response.status_code == 200

    # Replay the old token to verify database revocation.
    client.cookies.set(settings.session_cookie_name, token)

    response = client.get("/api/auth/me")
    assert response.status_code == 401

    user_session = db_session.query(UserSession).first()
    assert user_session.revoked_at is not None


def test_employee_cannot_create_invitation(client, employee_user):
    client.post(
        "/api/auth/login",
        json={
            "email": "employee@test.com",
            "password": "EmployeePass123!",
        },
    )

    response = client.post(
        "/api/auth/invitations",
        json={"email": "new@test.com", "department": "Engineering"},
    )

    assert response.status_code == 403


def test_admin_can_create_invitation(client, admin_user):
    client.post(
        "/api/auth/login",
        json={
            "email": "admin@test.com",
            "password": "AdminPassword123!",
        },
    )

    response = client.post(
        "/api/auth/invitations",
        json={"email": "new@test.com", "department": "Engineering"},
    )

    assert response.status_code == 201
    assert response.json()["email"] == "new@test.com"
    assert response.json()["invitation_token"]


def test_employee_registration(client, db_session, admin_user):
    raw_token = "test-invitation-token-123456789"

    invitation = Invitation(
        email="newemployee@test.com",
        role="employee",
        department="Engineering",
        token_hash=hash_token(raw_token),
        invited_by=admin_user.id,
        expires_at=datetime.now(timezone.utc) + timedelta(days=1),
    )

    db_session.add(invitation)
    db_session.commit()

    response = client.post(
        "/api/auth/register",
        json={
            "token": raw_token,
            "email": "newemployee@test.com",
            "full_name": "New Employee",
            "password": "NewEmployeePass123!",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "employee"
    assert response.json()["department"] == "Engineering"
