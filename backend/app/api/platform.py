from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import authorize_organization, require_roles
from app.core.database import get_db
from app.core.security import hash_password
from app.models import Organization, Role, User
from app.schemas.platform import OrganizationCreate, OrganizationOut, UserCreate, UserOut

router = APIRouter(tags=["Organizations and Users"])


@router.get("/api/organizations", response_model=list[OrganizationOut])
def list_organizations(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.PLATFORM_ADMIN)),
) -> list[Organization]:
    return list(db.scalars(select(Organization)).all())


@router.post("/api/organizations", response_model=OrganizationOut, status_code=status.HTTP_201_CREATED)
def create_organization(
    payload: OrganizationCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(Role.PLATFORM_ADMIN)),
) -> Organization:
    if db.scalar(select(Organization).where(Organization.slug == payload.slug)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Organization slug already exists.")
    organization = Organization(name=payload.name, slug=payload.slug)
    db.add(organization)
    db.commit()
    db.refresh(organization)
    return organization


@router.get("/api/users", response_model=list[UserOut])
def list_users(
    organization_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.ORGANIZATION_ADMIN)),
) -> list[User]:
    statement = select(User)
    if organization_id is not None:
        authorize_organization(user, organization_id)
        statement = statement.where(User.organization_id == organization_id)
    elif user.role != Role.PLATFORM_ADMIN.value:
        statement = statement.where(User.organization_id == user.organization_id)
    return list(db.scalars(statement).all())


@router.post("/api/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.ORGANIZATION_ADMIN)),
) -> User:
    if payload.organization_id is not None:
        authorize_organization(user, payload.organization_id)
    elif user.role != Role.PLATFORM_ADMIN.value:
        payload.organization_id = user.organization_id
    if payload.role == Role.PLATFORM_ADMIN.value and user.role != Role.PLATFORM_ADMIN.value:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only platform administrators can create platform administrators.")
    if db.scalar(select(User).where(User.email == payload.email.lower())):
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already exists.")
    created = User(
        email=payload.email.lower(),
        name=payload.name,
        password_hash=hash_password(payload.password),
        role=payload.role,
        organization_id=payload.organization_id,
    )
    db.add(created)
    db.commit()
    db.refresh(created)
    return created
