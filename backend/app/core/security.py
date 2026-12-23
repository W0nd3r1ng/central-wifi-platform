from datetime import datetime, timedelta, timezone
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_context.verify(password, password_hash)


def create_access_token(subject: str, role: str, organization_id: int | None) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_ACCESS_MINUTES)
    payload = {"sub": subject, "role": role, "organization_id": organization_id, "exp": expires}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except JWTError as exc:
        raise ValueError("Invalid or expired access token.") from exc


def encrypt_credentials(value: str) -> str:
    if not settings.CREDENTIAL_ENCRYPTION_KEY:
        raise RuntimeError("CREDENTIAL_ENCRYPTION_KEY is required before storing controller credentials.")
    return Fernet(settings.CREDENTIAL_ENCRYPTION_KEY).encrypt(value.encode()).decode()


def decrypt_credentials(value: str) -> str:
    try:
        return Fernet(settings.CREDENTIAL_ENCRYPTION_KEY).decrypt(value.encode()).decode()
    except (InvalidToken, ValueError) as exc:
        raise RuntimeError("Unable to decrypt stored controller credentials.") from exc
