from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import Role, User


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentication required.")
    try:
        payload = decode_access_token(authorization.removeprefix("Bearer "))
    except ValueError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc)) from exc

    email = payload.get("sub")
    user = db.scalar(select(User).where(User.email == email))
    if not user or not user.enabled:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User is inactive or unavailable.")
    return user


def require_roles(*roles: Role):
    def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role == Role.PLATFORM_ADMIN.value:
            return user
        if user.role not in {role.value for role in roles}:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Insufficient permissions.")
        return user
    return dependency


def authorize_organization(user: User, organization_id: int) -> None:
    if user.role == Role.PLATFORM_ADMIN.value:
        return
    if user.organization_id != organization_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Organization access denied.")
