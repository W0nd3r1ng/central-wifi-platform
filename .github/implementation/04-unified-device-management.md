# Task 04 — Unified Device Management

## Objective

Implement vendor-independent device retrieval using the existing controller registry, ControllerService, shared adapter interface, and unified Device schema.

The platform must retrieve devices from a selected controller and site, normalize the vendor-specific responses, and return a consistent list of Device objects.

The existing Omada integration must remain functional.

## Current Architecture

The backend currently includes:

- `app/adapters/base.py`
- `app/adapters/omada/client.py`
- `app/adapters/omada/mapper.py`
- `app/core/controller_registry.py`
- `app/services/controller_service.py`
- `app/schemas/device.py`
- `app/schemas/site.py`
- `app/api/controllers.py`
- `app/api/omada.py`

Existing capabilities:

- Controller registry and adapter registration.
- Shared controller adapter interface.
- ControllerService.
- Unified Site schema.
- Omada site normalization.
- Unified site API.
- Omada device retrieval.
- Omada device normalization.

Existing device endpoint:

`GET /api/omada/sites/{site_id}/devices`

Existing vendor-independent site endpoint:

`GET /api/controllers/{controller_id}/sites`

## Implementation Requirements

### 1. Review the Unified Device Schema

Inspect:

`app/schemas/device.py`

Use the existing Device model as the standard platform device representation.

Do not create a duplicate device schema.

Review the existing fields and ensure they support the current device normalization requirements.

Preserve the existing field names unless a necessary compatibility issue is identified.

Do not introduce unnecessary fields or assumptions about other vendors.

### 2. Review and Improve Device Normalization

Inspect:

`app/adapters/omada/mapper.py`

Keep the existing `normalize_device()` function responsible for translating raw Omada device responses into the shared Device schema.

Requirements:

- Preserve device identifier mapping.
- Preserve device name mapping.
- Set vendor to `omada`.
- Map model, IP address, MAC address, firmware version, and uptime when available.
- Associate each device with the requested site ID.
- Handle missing optional fields safely.
- Handle missing device identifiers explicitly.

### 3. Standardize Device Types and Statuses

Inspect actual existing Omada field mappings before implementing changes.

Establish a consistent platform representation for common device types where the source data supports reliable identification.

Suggested platform device types:

- `access_point`
- `switch`
- `gateway`
- `router`
- `unknown`

Suggested platform statuses:

- `online`
- `offline`
- `unknown`

Requirements:

- Do not invent device types or statuses.
- Do not assume undocumented numeric status values.
- Use verified Omada response fields and known mappings.
- Preserve `unknown` when the available information is insufficient.
- Keep vendor-specific mapping inside the Omada mapper.

### 4. Extend the Shared Adapter Contract

Inspect:

`app/adapters/base.py`

Ensure the adapter contract supports retrieving and normalizing devices for a selected site.

The interface should establish a consistent operation for:

`get_devices(site_id: str)`

and a vendor-specific normalization operation returning:

`list[Device]`

Requirements:

- Keep Omada-specific implementation outside the base adapter.
- Use appropriate type hints.
- Preserve compatibility with the existing Omada adapter.
- Avoid duplicating normalization logic in ControllerService or FastAPI routes.

### 5. Update ControllerService

Inspect:

`app/services/controller_service.py`

Implement or update a vendor-independent operation for retrieving normalized devices.

Expected responsibility:

1. Receive controller ID and site ID.
2. Resolve the controller adapter through ControllerRegistry.
3. Retrieve raw device information from the adapter.
4. Normalize the response through the adapter.
5. Return a list of unified Device objects.

The service must not contain vendor-specific field mappings.

Preserve the existing normalized site retrieval operation.

### 6. Add the Vendor-Independent Device API

Create or update:

`app/api/controllers.py`

Add:

`GET /api/controllers/{controller_id}/sites/{site_id}/devices`

Requirements:

- Accept controller ID and site ID as path parameters.
- Retrieve devices through ControllerService.
- Return a list of unified Device objects.
- Return an empty list when the controller successfully reports no devices.
- Handle unknown controllers appropriately.
- Avoid exposing credentials.
- Keep the route thin and vendor-independent.

### 7. Preserve the Existing Omada Endpoint

Keep the existing endpoint:

`GET /api/omada/sites/{site_id}/devices`

Preserve its existing response behavior and format.

Do not remove or break existing Omada-specific endpoints.

### 8. Testing

Create or extend tests under:

`backend/tests/`

Test:

1. Device schema validation.
2. Omada device normalization.
3. Device type normalization.
4. Device status normalization.
5. Missing optional device fields.
6. Missing device identifiers.
7. ControllerService normalized device retrieval.
8. Vendor-independent device API response.
9. Unknown controller handling.
10. Empty device inventory.
11. Existing Omada device endpoint compatibility.
12. Existing unified site endpoint compatibility.
13. Existing registry and adapter tests.

Use mock adapters and representative sample responses for unit tests.

Do not require physical EAP devices for unit testing.

Do not claim that real hardware field mappings are verified unless tested against an actual adopted device.

## Architecture Constraints

- Reuse the existing Device schema.
- Preserve the shared adapter architecture.
- Keep vendor-specific normalization inside vendor adapters.
- Keep ControllerService vendor-independent.
- Keep FastAPI routes thin.
- Preserve existing site management.
- Preserve existing Omada endpoints.
- Do not introduce database persistence.
- Do not implement additional vendors.
- Do not expose credentials.
- Avoid unnecessary dependencies.
- Do not perform unrelated refactoring.

## Acceptance Criteria

The task is complete when:

1. The existing Device schema is reused.
2. Omada device normalization returns unified Device objects.
3. The shared adapter contract supports device normalization.
4. ControllerService returns normalized devices.
5. The new vendor-independent device endpoint works.
6. The existing Omada device endpoint remains compatible.
7. Existing site functionality remains intact.
8. Empty device inventory is handled correctly.
9. Relevant tests pass.
10. The application imports successfully.

## Final Report

Report:

- Files created.
- Files modified.
- Device schema changes, if any.
- Device type and status mappings.
- Normalization implementation.
- New API endpoint.
- Existing endpoint compatibility.
- Tests executed and actual results.
- Any remaining limitations.

Do not implement database persistence, additional vendor integrations, frontend features, or unrelated functionality in this task.