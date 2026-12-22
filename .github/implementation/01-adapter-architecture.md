# Task 01 — Vendor Adapter Architecture

## Objective

Introduce a shared adapter interface for the Central WiFi Management Platform.

The goal is to establish a consistent contract that all vendor integrations must follow.

Initial implementation must preserve the existing working Omada integration.

## Current Project Context

The backend currently uses:

- FastAPI
- HTTPX
- Pydantic
- Pydantic Settings

Existing Omada implementation:

- `app/adapters/omada/client.py`
- `app/adapters/omada/mapper.py`
- `app/api/omada.py`
- `app/schemas/device.py`
- `app/core/config.py`

Existing functionality:

- Retrieve Omada sites.
- Retrieve devices for a selected site.
- Normalize Omada device responses into the shared Device schema.

The existing device endpoint is:

`GET /api/omada/sites/{site_id}/devices`

Do not remove or break existing functionality.

## Implementation Requirements

### 1. Create a Shared Adapter Interface

Create:

`app/adapters/base.py`

Define an abstract base class named `BaseControllerAdapter`.

The interface should establish asynchronous operations for:

- `get_sites()`
- `get_devices(site_id: str)`

Use Python's abstract base class functionality.

The methods should define the expected return contracts and include appropriate type hints.

Do not implement vendor-specific HTTP requests inside the base class.

### 2. Update the Omada Adapter

Update the existing Omada client so that it implements `BaseControllerAdapter`.

Preserve its existing:
- Authentication behavior.
- Environment-based configuration.
- HTTPX communication.
- Site retrieval.
- Device retrieval.

Do not change the existing Omada API endpoint paths.

### 3. Keep Normalization Separate

The existing `mapper.py` must remain responsible for converting raw Omada device data into the shared Device schema.

Do not move normalization logic into the base adapter.

Do not change the existing Device schema unless absolutely necessary.

### 4. Prepare for Additional Vendors

The architecture must allow future implementations such as:

- UniFi adapter
- MikroTik adapter
- OpenWrt adapter

Do not implement these vendors yet.

Do not create placeholder implementations that pretend to communicate with real controllers.

### 5. Error Handling

Keep controller communication errors separate from shared adapter definitions.

Do not silently swallow errors in the adapter interface.

Preserve the existing API behavior unless a change is required for compatibility.

## Acceptance Criteria

The task is complete only when:

1. `BaseControllerAdapter` exists.
2. `OmadaClient` implements the shared interface.
3. Existing Omada site retrieval still works.
4. Existing Omada device retrieval still works.
5. Device normalization remains separate.
6. No controller credentials are exposed.
7. The project imports successfully.
8. The implementation is ready for future vendor adapters.

## Testing

Run appropriate backend validation.

Test these existing endpoints:

- `GET /api/omada/sites`
- `GET /api/omada/sites/{site_id}/devices`

The current Omada controller may return an empty device list because no physical devices have been adopted.

An empty list is acceptable if the controller request succeeds.

## Final Report

After implementation, report:

- Files created.
- Files modified.
- Architectural changes.
- Tests executed and their actual results.
- Any remaining issues.

Do not proceed to UniFi, MikroTik, OpenWrt, frontend development, or database implementation as part of this task.