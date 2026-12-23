
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import Role, User


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Authentication required.",
        )

    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            str(exc),
        ) from exc

    email = payload.get("sub")
    user = db.scalar(select(User).where(User.email == email))

    if not user or not user.enabled:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "User is inactive or unavailable.",
        )

    return user


def require_roles(*roles: Role):
    def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role == Role.PLATFORM_ADMIN.value:
            return user
        if user.role not in {role.value for role in roles}:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "Insufficient permissions.",
            )
        return user

    return dependency


def authorize_organization(user: User, organization_id: int) -> None:
    if user.role == Role.PLATFORM_ADMIN.value:
        return
    if user.organization_id != organization_id:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Organization access denied.",
        )
