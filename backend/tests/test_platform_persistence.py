import os
import tempfile
import unittest

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import Base, SessionLocal, engine
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.models import Organization, Role, User


class PlatformPersistenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        Base.metadata.create_all(bind=engine)

    def test_password_hash_round_trip(self) -> None:
        password_hash = hash_password("test-password")
        self.assertTrue(verify_password("test-password", password_hash))
        self.assertFalse(verify_password("wrong-password", password_hash))

    def test_jwt_identity_and_role_claims(self) -> None:
        token = create_access_token("operator@example.com", Role.ORGANIZATION_OPERATOR.value, 42)
        payload = decode_access_token(token)
        self.assertEqual(payload["sub"], "operator@example.com")
        self.assertEqual(payload["role"], Role.ORGANIZATION_OPERATOR.value)
        self.assertEqual(payload["organization_id"], 42)

    def test_organization_user_persistence(self) -> None:
        with SessionLocal() as db:
            slug = f"test-{os.getpid()}"
            organization = Organization(name=f"Test {os.getpid()}", slug=slug)
            db.add(organization)
            db.flush()
            db.add(User(
                email=f"user-{os.getpid()}@example.com",
                name="Test User",
                password_hash=hash_password("password"),
                role=Role.READ_ONLY.value,
                organization_id=organization.id,
            ))
            db.commit()
            stored = db.scalar(select(User).where(User.organization_id == organization.id))
            self.assertIsNotNone(stored)
            self.assertEqual(stored.organization.slug, organization.slug)
