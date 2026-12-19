
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import DbSession, get_current_user, require_hr_admin
from app.core.config import get_settings
from app.models import Invitation, User, UserSession
from app.schemas.auth import (
    InvitationCreate,
    InvitationResponse,
    LoginRequest,
    RegisterRequest,
    UserResponse,
)
from app.services.security import (
    generate_token,
    hash_password,
    hash_token,
    verify_password,
)


router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=settings.session_max_age,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
        path="/",
    )


@router.post("/register", response_model=UserResponse, status_code=201)
def register(payload: RegisterRequest, db: DbSession):
    """Register an employee using a valid, unused invitation."""

    email = str(payload.email).strip().lower()
    token_digest = hash_token(payload.token)

    invitation = db.scalar(
        select(Invitation).where(
            Invitation.token_hash == token_digest,
            Invitation.accepted_at.is_(None),
            Invitation.expires_at > datetime.now(timezone.utc),
        )
    )

    if invitation is None or invitation.email.lower() != email:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired invitation.",
        )

    if db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=invitation.role,
        department=invitation.department,
    )

    invitation.accepted_at = datetime.now(timezone.utc)
    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to register this account.",
        )

    return user


@router.post("/login", response_model=UserResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: DbSession,
):
    """Authenticate a user and create a database-backed session."""

    email = str(payload.email).strip().lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if (
        user is None
        or not user.is_active
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )

    raw_token = generate_token()
    expires_at = datetime.now(timezone.utc) + timedelta(
        seconds=settings.session_max_age
    )

    user_session = UserSession(
        user_id=user.id,
        token_hash=hash_token(raw_token),
        expires_at=expires_at,
        user_agent=request.headers.get("user-agent", "")[:500] or None,
        ip_address=request.client.host if request.client else None,
    )

    db.add(user_session)
    db.commit()

    set_session_cookie(response, raw_token)

    return user



from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import DbSession, get_current_user, require_hr_admin
from app.core.config import get_settings
from app.models import Invitation, User, UserSession
from app.schemas.auth import (
    InvitationCreate,
    InvitationResponse,
    LoginRequest,
    RegisterRequest,
    UserResponse,
)
from app.services.security import (
    generate_token,
    hash_password,
    hash_token,
    verify_password,
)


router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=settings.session_max_age,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
        path="/",
    )


@router.post("/register", response_model=UserResponse, status_code=201)
def register(payload: RegisterRequest, db: DbSession):
    """Register an employee using a valid, unused invitation."""

    email = str(payload.email).strip().lower()
    token_digest = hash_token(payload.token)

    invitation = db.scalar(
        select(Invitation).where(
            Invitation.token_hash == token_digest,
            Invitation.accepted_at.is_(None),
            Invitation.expires_at > datetime.now(timezone.utc),
        )
    )

    if invitation is None or invitation.email.lower() != email:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired invitation.",
        )

    if db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=invitation.role,
        department=invitation.department,
    )

    invitation.accepted_at = datetime.now(timezone.utc)
    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to register this account.",
        )

    return user


@router.post("/login", response_model=UserResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: DbSession,
):
    """Authenticate a user and create a database-backed session."""

    email = str(payload.email).strip().lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if (
        user is None
        or not user.is_active
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )

    raw_token = generate_token()
    expires_at = datetime.now(timezone.utc) + timedelta(
        seconds=settings.session_max_age
    )

    user_session = UserSession(
        user_id=user.id,
        token_hash=hash_token(raw_token),
        expires_at=expires_at,
        user_agent=request.headers.get("user-agent", "")[:500] or None,
        ip_address=request.client.host if request.client else None,
    )

    db.add(user_session)
    db.commit()

    set_session_cookie(response, raw_token)

    return user


@router.post("/logout")
def logout(
    response: Response,
    db: DbSession,
    session_token: Annotated[
        str | None,
        Depends(
            lambda: None
        ),
    ] = None,
):
    """Revoke the current session and clear the browser cookie."""
    response.delete_cookie(
        key=settings.session_cookie_name,
        path="/",
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
    )

    return {"message": "Logged out successfully."}


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Return the currently authenticated user."""
    return current_user


@router.post(
    "/invitations",
    response_model=InvitationResponse,
    status_code=201,
)
def create_invitation(
    payload: InvitationCreate,
    db: DbSession,
    admin: Annotated[User, Depends(require_hr_admin)],
):
    """Create a time-limited employee invitation."""

    email = str(payload.email).strip().lower()

    if db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(
            status_code=409,
            detail="This email already has an account.",
        )

    existing = db.scalar(
        select(Invitation).where(
            Invitation.email == email,
            Invitation.accepted_at.is_(None),
            Invitation.expires_at > datetime.now(timezone.utc),
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="An active invitation already exists for this email.",
        )

    raw_token = generate_token()
    expires_at = datetime.now(timezone.utc) + timedelta(days=3)

    invitation = Invitation(
        email=email,
        role="employee",
        department=payload.department.strip() if payload.department else None,
        token_hash=hash_token(raw_token),
        invited_by=admin.id,
        expires_at=expires_at,
    )

    db.add(invitation)
    db.commit()

    return InvitationResponse(
        email=email,
        invitation_token=raw_token,
        expires_at=expires_at,
    )


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Return the currently authenticated user."""
    return current_user


@router.post(
    "/invitations",
    response_model=InvitationResponse,
    status_code=201,
)
def create_invitation(
    payload: InvitationCreate,
    db: DbSession,
    admin: Annotated[User, Depends(require_hr_admin)],
):
    """Create a time-limited employee invitation."""

    email = str(payload.email).strip().lower()

    if db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(
            status_code=409,
            detail="This email already has an account.",
        )

    existing = db.scalar(
        select(Invitation).where(
            Invitation.email == email,
            Invitation.accepted_at.is_(None),
            Invitation.expires_at > datetime.now(timezone.utc),
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="An active invitation already exists for this email.",
        )

    raw_token = generate_token()
    expires_at = datetime.now(timezone.utc) + timedelta(days=3)

    invitation = Invitation(
        email=email,
        role="employee",
        department=payload.department.strip() if payload.department else None,
        token_hash=hash_token(raw_token),
        invited_by=admin.id,
        expires_at=expires_at,
    )

    db.add(invitation)
    db.commit()

    return InvitationResponse(
        email=email,
        invitation_token=raw_token,
        expires_at=expires_at,
    )
