# Task 03 — Unified Site Management

## Objective

Implement a vendor-independent site management layer.

The platform must be able to retrieve site information from registered controller adapters and expose it using a consistent Pydantic schema.

The existing Omada integration must remain functional.

## Current Architecture

The backend currently contains:

- `app/adapters/base.py`
- `app/adapters/omada/client.py`
- `app/adapters/omada/mapper.py`
- `app/api/omada.py`
- `app/core/controller_registry.py`
- `app/services/controller_service.py`
- `app/schemas/device.py`

The existing platform already supports:

- Controller registration and lookup.
- ControllerService operations.
- Omada site retrieval.
- Omada device retrieval.
- Device normalization.

The current Omada site endpoint is:

`GET /api/omada/sites`

The existing Omada site identifier is:

`6b29dda46f6cc890e5600687`

## Implementation Requirements

### 1. Create a Unified Site Schema

Create:

`app/schemas/site.py`

Define a Pydantic model named `Site`.

Include the following fields:

- `id`: string, required.
- `name`: string, required.
- `vendor`: string, required.
- `region`: optional string.
- `timezone`: optional string.
- `description`: optional string.
- `controller_id`: optional string.

Use appropriate type hints and optional defaults.

The schema must not contain Omada-specific field names.

### 2. Implement Site Normalization

Update:

`app/adapters/omada/mapper.py`

Add a function:

`normalize_site(raw: dict, controller_id: str) -> Site`

Map the existing Omada response fields:

| Omada field | Unified field |
|---|---|
| siteId | id |
| name | name |
| region | region |
| timeZone | timezone |

Set:

- `vendor` to `omada`.
- `controller_id` to the identifier of the registered controller.

Do not invent missing values.

Handle missing site identifiers safely.

Keep existing device normalization intact.

### 3. Extend the Adapter Contract Where Necessary

Inspect `BaseControllerAdapter`.

Introduce a clean mechanism for vendor adapters to normalize their own site responses into the shared Site schema.

The normalization responsibility must remain vendor-specific.

Requirements:

- Avoid putting Omada-specific logic in the base adapter.
- Keep the interface compatible with the existing Omada implementation.
- Do not duplicate mapping logic in FastAPI routes or ControllerService.
- Use appropriate return type annotations.

Future adapters must be able to implement the same site normalization contract.

### 4. Update ControllerService

Update:

`app/services/controller_service.py`

Add or extend an operation that retrieves normalized sites from a selected controller.

Requirements:

- Resolve the controller through ControllerRegistry.
- Retrieve raw sites through the registered adapter.
- Normalize sites using the adapter's site normalization implementation.
- Return a list of unified Site objects.
- Preserve existing device retrieval behavior.

The service must not contain vendor-specific mapping logic.

### 5. Add a Vendor-Independent Site API

Create a new API endpoint:

`GET /api/controllers/{controller_id}/sites`

Requirements:

- Accept the registered controller identifier.
- Retrieve normalized sites through ControllerService.
- Return a list of unified Site objects.
- Do not expose controller credentials.
- Handle unknown controllers appropriately.
- Keep route logic separate from vendor-specific implementation.

Use the existing API structure and conventions.

### 6. Preserve the Existing Omada Endpoint

Keep:

`GET /api/omada/sites`

This existing endpoint must continue returning its original Omada response format to avoid breaking existing consumers.

Do not remove or silently change the response format.

The new vendor-independent endpoint is additional functionality.

### 7. Testing

Create or extend tests under:

`backend/tests/`

Test:

1. Site schema validation.
2. Omada site normalization.
3. Correct vendor assignment.
4. Correct controller ID assignment.
5. Handling missing optional site fields.
6. Handling missing site identifiers.
7. ControllerService returning normalized sites.
8. Vendor-independent API route returning normalized sites.
9. Unknown controller handling.
10. Existing Omada site endpoint retaining its response format.
11. Existing device functionality remaining intact.

Use mock adapters for unit tests where appropriate.

No physical network devices are required.

## Architecture Constraints

- Preserve the shared adapter architecture.
- Keep vendor-specific normalization inside vendor adapters.
- Keep ControllerService vendor-independent.
- Keep FastAPI routes thin.
- Preserve existing Omada device normalization.
- Do not introduce database persistence.
- Do not implement additional vendors.
- Do not expose secrets.
- Avoid unnecessary dependencies.
- Do not rewrite unrelated modules.

## Acceptance Criteria

The task is complete when:

1. A unified Site schema exists.
2. Omada site normalization works.
3. The adapter contract supports site normalization.
4. ControllerService returns normalized sites.
5. The new vendor-independent site endpoint works.
6. The existing Omada endpoint remains compatible.
7. Existing device functionality remains intact.
8. Relevant unit tests pass.
9. The application imports successfully.

## Final Report

Report:

- Files created.
- Files modified.
- Site schema design.
- Normalization implementation.
- New API endpoint.
- Existing endpoint compatibility.
- Tests executed and actual results.
- Any remaining limitations.

Do not implement database persistence, additional vendors, frontend features, or unrelated functionality in this task.