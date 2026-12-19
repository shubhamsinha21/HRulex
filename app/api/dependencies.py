
from datetime import datetime, timezone
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models import User, UserSession
from app.services.security import hash_token


settings = get_settings()

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    db: DbSession,
    session_token: Annotated[
        str | None,
        Cookie(alias=settings.session_cookie_name),
    ] = None,
) -> User:
    """Resolve the authenticated user from their database-backed session."""

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required.",
    )

    if not session_token:
        raise unauthorized

    token_hash = hash_token(session_token)

    user_session = db.scalar(
        select(UserSession).where(
            UserSession.token_hash == token_hash,
            UserSession.revoked_at.is_(None),
            UserSession.expires_at > datetime.now(timezone.utc),
        )
    )

    if user_session is None:
        raise unauthorized

    user = db.get(User, user_session.user_id)

    if user is None or not user.is_active:
        raise unauthorized

    return user


def require_hr_admin(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Allow access only to authenticated HR Admin users."""

    if current_user.role != "hr_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="HR Admin permission required.",
        )

    return current_user
