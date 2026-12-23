import json
import unittest
from cryptography.fernet import Fernet
from unittest.mock import AsyncMock, patch

from sqlalchemy.orm import Session

from app.adapters.omada.client import OmadaClient
from app.core.adapter_factory import (
    IncompleteControllerConfigError,
    UnsupportedVendorError,
    build_adapter,
)
from app.core.config import settings
from app.core.controller_registry import ControllerRegistry
from app.core.database import SessionLocal
from app.core.security import encrypt_credentials
from app.models import Controller
from app.services.controller_service import ControllerService


class DatabaseAdapterLifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.previous_key = settings.CREDENTIAL_ENCRYPTION_KEY
        settings.CREDENTIAL_ENCRYPTION_KEY = Fernet.generate_key().decode()

    def tearDown(self) -> None:
        settings.CREDENTIAL_ENCRYPTION_KEY = self.previous_key

    def make_controller(
        self,
        controller_id: str = "omada-local",
        address: str = "https://controller.local:8043",
        api_key: str = "secret-key",
        omada_id: str = "omada-id",
        vendor: str = "omada",
        enabled: bool = True,
        verify_ssl: bool = False,
    ) -> Controller:
        return Controller(
            id=controller_id,
            organization_id=1,
            name=controller_id,
            vendor=vendor,
            address=address,
            enabled=enabled,
            verify_ssl=verify_ssl,
            credentials_encrypted=(
                encrypt_credentials(json.dumps({"api_key": api_key}))
                if vendor == "omada"
                else None
            ),
            connection_settings=json.dumps({"omada_id": omada_id})
            if vendor == "omada"
            else None,
        )

    def test_dynamic_controller_adapter_construction(self) -> None:
        controller = self.make_controller()

        adapter = build_adapter(controller)

        self.assertIsInstance(adapter, OmadaClient)
        self.assertEqual(adapter.base_url, "https://controller.local:8043")
        self.assertEqual(adapter.omada_id, "omada-id")
        self.assertEqual(adapter.api_key, "secret-key")
        self.assertFalse(adapter.verify_ssl)

    def test_ssl_and_address_are_controller_specific(self) -> None:
        adapter = build_adapter(
            self.make_controller(
                address="https://10.0.0.20:8043/",
                verify_ssl=True,
            )
        )
        self.assertEqual(adapter.base_url, "https://10.0.0.20:8043")
        self.assertTrue(adapter.verify_ssl)

    def test_disabled_controller_is_rejected(self) -> None:
        with self.assertRaises(IncompleteControllerConfigError):
            build_adapter(self.make_controller(enabled=False))

    def test_missing_api_key_is_rejected(self) -> None:
        controller = self.make_controller()
        controller.credentials_encrypted = encrypt_credentials(json.dumps({}))
        with self.assertRaises(IncompleteControllerConfigError):
            build_adapter(controller)

    def test_missing_omada_id_is_rejected(self) -> None:
        controller = self.make_controller()
        controller.connection_settings = json.dumps({})
        with self.assertRaises(IncompleteControllerConfigError):
            build_adapter(controller)

    def test_unsupported_vendor_is_rejected(self) -> None:
        with self.assertRaises(UnsupportedVendorError):
            build_adapter(self.make_controller(vendor="unifi"))

    def test_two_controllers_keep_separate_credentials(self) -> None:
        first = build_adapter(
            self.make_controller("omada-one", "https://one.local", "key-one", "id-one")
        )
        second = build_adapter(
            self.make_controller("omada-two", "https://two.local", "key-two", "id-two")
        )
        self.assertEqual(first.base_url, "https://one.local")
        self.assertEqual(second.base_url, "https://two.local")
        self.assertEqual(first.api_key, "key-one")
        self.assertEqual(second.api_key, "key-two")
        self.assertEqual(first.omada_id, "id-one")
        self.assertEqual(second.omada_id, "id-two")


class DatabaseAdapterResolutionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.previous_key = settings.CREDENTIAL_ENCRYPTION_KEY
        settings.CREDENTIAL_ENCRYPTION_KEY = Fernet.generate_key().decode()

    def tearDown(self) -> None:
        settings.CREDENTIAL_ENCRYPTION_KEY = self.previous_key

    async def test_database_resolution_health_and_cache_refresh(self) -> None:
        with SessionLocal() as db:
            db.query(Controller).filter(Controller.id == "omada-local").delete()
            db.commit()
            controller = Controller(
                id="omada-local",
                organization_id=1,
                name="Omada Local",
                vendor="omada",
                address="https://192.0.2.10:8043",
                enabled=True,
                verify_ssl=False,
                credentials_encrypted=encrypt_credentials(
                    json.dumps({"api_key": "first-key"})
                ),
                connection_settings=json.dumps({"omada_id": "omada-1"}),
            )
            db.add(controller)
            db.commit()

            registry = ControllerRegistry()
            service = ControllerService(registry)
            first = service.resolve_adapter("omada-local", db)
            self.assertIsInstance(first, OmadaClient)
            self.assertEqual(first.api_key, "first-key")

            controller.credentials_encrypted = encrypt_credentials(
                json.dumps({"api_key": "second-key"})
            )
            db.commit()
            second = service.resolve_adapter("omada-local", db)
            self.assertIsNot(first, second)
            self.assertEqual(second.api_key, "second-key")

            db.delete(controller)
            db.commit()
            registry.remove("omada-local")
            self.assertFalse(registry.contains("omada-local"))

    async def test_disabled_controller_rejected_by_service(self) -> None:
        from app.core.adapter_factory import IncompleteControllerConfigError
        with SessionLocal() as db:
            db.query(Controller).filter(Controller.id == "omada-disabled").delete()
            controller = Controller(
                id="omada-disabled",
                organization_id=1,
                name="Disabled",
                vendor="omada",
                address="https://192.0.2.11",
                enabled=False,
                verify_ssl=False,
                credentials_encrypted=encrypt_credentials(
                    json.dumps({"api_key": "key"})
                ),
                connection_settings=json.dumps({"omada_id": "omada-2"}),
            )
            db.add(controller)
            db.commit()
            with self.assertRaises(IncompleteControllerConfigError):
                ControllerService(ControllerRegistry()).resolve_adapter(
                    "omada-disabled",
                    db,
                )

    async def test_health_check_uses_database_adapter(self) -> None:
        with SessionLocal() as db:
            db.query(Controller).filter(Controller.id == "omada-health").delete()
            controller = Controller(
                id="omada-health",
                organization_id=1,
                name="Omada Health",
                vendor="omada",
                address="https://192.0.2.12",
                enabled=True,
                verify_ssl=False,
                credentials_encrypted=encrypt_credentials(
                    json.dumps({"api_key": "health-key"})
                ),
                connection_settings=json.dumps({"omada_id": "omada-health-id"}),
            )
            db.add(controller)
            db.commit()

            service = ControllerService(ControllerRegistry())
            adapter = service.resolve_adapter("omada-health", db)
            with patch.object(
                OmadaClient,
                "get_sites",
                new=AsyncMock(return_value={"result": []}),
            ):
                result = await service.check_health("omada-health", db)

            self.assertTrue(result["available"])
            self.assertEqual(result["status"], "healthy")


if __name__ == "__main__":
    unittest.main()
