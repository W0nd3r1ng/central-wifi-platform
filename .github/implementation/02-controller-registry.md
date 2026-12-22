# Task 02 — Controller Registry and Management Layer

## Objective

Introduce a centralized controller registry and management service.

The purpose is to separate FastAPI routes from vendor-specific adapter implementations.

The platform must be able to identify and retrieve the appropriate adapter through a central registry rather than directly instantiating vendor clients inside API route modules.

The existing Omada integration must remain functional.

## Current Architecture

The backend currently contains:

- `app/adapters/base.py`
- `app/adapters/omada/client.py`
- `app/adapters/omada/mapper.py`
- `app/api/omada.py`
- `app/schemas/device.py`
- `app/core/config.py`

The `BaseControllerAdapter` interface currently defines:

- `get_sites()`
- `get_devices(site_id: str)`

`OmadaClient` implements this interface.

Omada controller configuration is currently loaded from environment variables.

## Implementation Requirements

### 1. Create a Controller Registry

Create:

`app/core/controller_registry.py`

Implement a `ControllerRegistry` responsible for registering and retrieving controller adapter instances.

Requirements:

- Register adapters using a unique controller identifier.
- Retrieve an adapter using its controller identifier.
- Prevent accidental duplicate registrations.
- Provide a clear error when a requested controller is not registered.
- Keep vendor-specific implementation details outside the registry.
- Use the existing `BaseControllerAdapter` interface.

The registry must not contain vendor-specific HTTP requests.

### 2. Create a Controller Management Service

Create:

`app/services/controller_service.py`

Create the services directory if it does not already exist.

Implement a `ControllerService` responsible for coordinating controller operations.

It should:

- Retrieve sites from a selected controller.
- Retrieve devices from a selected controller and site.
- Resolve the appropriate adapter through `ControllerRegistry`.
- Return adapter results without unnecessarily modifying vendor response data.

The service must not implement vendor-specific authentication or HTTP communication.

### 3. Initialize the Existing Omada Controller

Integrate the existing Omada configuration with the new registry.

Requirements:

- Initialize the current Omada adapter using the existing environment configuration.
- Register it under a stable controller identifier.
- Do not expose the API key or other credentials.
- Do not hardcode secrets.
- Avoid creating duplicate Omada client instances unnecessarily.

No database integration is required in this task.

### 4. Integrate the Existing API Routes

Update the existing Omada API routes to use the ControllerService.

Existing endpoints must remain available:

- `GET /api/omada/sites`
- `GET /api/omada/sites/{site_id}/devices`

Preserve their current response behavior.

Do not introduce breaking changes to the existing API.

### 5. Prepare for Multiple Vendors

The registry must be designed so future adapters can be registered without changing the registry's internal implementation.

Future vendors:

- UniFi
- MikroTik
- OpenWrt

Do not implement these vendors in this task.

Do not create fake controller connections or placeholder responses.

### 6. Error Handling

- Define clear errors for unregistered controllers.
- Keep adapter communication errors separate from registry errors.
- Preserve appropriate HTTP error responses in FastAPI.
- Avoid silently hiding unexpected programming errors.
- Never expose credentials or sensitive configuration in error responses.

### 7. Testing

Create or extend tests under:

`backend/tests/`

Test the following:

1. Registering a controller adapter.
2. Retrieving a registered adapter.
3. Preventing duplicate controller registration.
4. Handling an unknown controller identifier.
5. ControllerService retrieving sites through the registry.
6. ControllerService retrieving devices through the registry.
7. Existing Omada routes continue working.

Use mock adapters for unit tests where appropriate.

Do not require physical network devices for unit testing.

Run the existing tests as well.

## Architecture Constraints

- Keep `BaseControllerAdapter` as the shared vendor contract.
- Keep vendor-specific HTTP communication inside vendor adapters.
- Keep Omada normalization inside `app/adapters/omada/mapper.py`.
- Keep registry logic separate from controller service logic.
- Do not introduce a database yet.
- Do not add unnecessary dependencies.
- Preserve existing environment configuration.
- Do not move or expose secrets.
- Do not rewrite unrelated modules.

## Acceptance Criteria

The task is complete when:

1. A central ControllerRegistry exists.
2. Adapters can be registered and retrieved by controller ID.
3. A ControllerService coordinates site and device operations.
4. Existing Omada API routes use the new service.
5. Existing API functionality remains intact.
6. Unit tests cover registry and service behavior.
7. Existing tests pass.
8. The application imports successfully.

## Final Report

Report:

- Files created.
- Files modified.
- Registry design.
- ControllerService responsibilities.
- Tests executed and actual results.
- Any remaining limitations.

Do not implement database persistence, additional vendor integrations, frontend features, or unrelated functionality in this task.