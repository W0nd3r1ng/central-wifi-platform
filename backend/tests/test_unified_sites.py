import unittest
from unittest.mock import AsyncMock, patch

from app.adapters.omada.mapper import normalize_site
from app.api.controllers import get_controller_sites
from app.schemas.site import Site


class SiteSchemaTests(unittest.TestCase):
    def test_site_schema_validation(self) -> None:
        site = Site(id="site-1", name="Test", vendor="omada")

        self.assertEqual(site.id, "site-1")
        self.assertEqual(site.name, "Test")
        self.assertEqual(site.vendor, "omada")
        self.assertIsNone(site.region)
        self.assertIsNone(site.timezone)


class OmadaSiteNormalizationTests(unittest.TestCase):
    def test_normalize_site_maps_unified_fields(self) -> None:
        raw = {
            "siteId": "site-1",
            "name": "Test",
            "region": "Asia",
            "timeZone": "Asia/Hong_Kong",
        }

        site = normalize_site(raw, "omada")

        self.assertEqual(site.id, "site-1")
        self.assertEqual(site.name, "Test")
        self.assertEqual(site.vendor, "omada")
        self.assertEqual(site.region, "Asia")
        self.assertEqual(site.timezone, "Asia/Hong_Kong")
        self.assertEqual(site.controller_id, "omada")

    def test_normalize_site_handles_missing_optional_fields(self) -> None:
        site = normalize_site(
            {"siteId": "site-1", "name": "Test"},
            "omada",
        )

        self.assertIsNone(site.region)
        self.assertIsNone(site.timezone)
        self.assertIsNone(site.description)

    def test_normalize_site_rejects_missing_identifier(self) -> None:
        with self.assertRaises(ValueError):
            normalize_site({"name": "Test"}, "omada")


class UnifiedSiteRouteTests(unittest.IsolatedAsyncioTestCase):
    async def test_vendor_independent_route_returns_sites(self) -> None:
        sites = [
            Site(
                id="site-1",
                name="Test",
                vendor="omada",
                controller_id="omada",
            )
        ]

        with patch(
            "app.api.controllers.controller_service.get_normalized_sites",
            new=AsyncMock(return_value=sites),
        ) as get_sites_mock:
            result = await get_controller_sites("omada")

        self.assertEqual(result, sites)
        get_sites_mock.assert_awaited_once_with("omada")

    async def test_unknown_controller_is_handled(self) -> None:
        from fastapi import HTTPException
        from app.core.controller_registry import ControllerNotRegisteredError

        with patch(
            "app.api.controllers.controller_service.get_normalized_sites",
            new=AsyncMock(
                side_effect=ControllerNotRegisteredError("unknown")
            ),
        ):
            with self.assertRaises(HTTPException) as context:
                await get_controller_sites("unknown")

        self.assertEqual(context.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()
