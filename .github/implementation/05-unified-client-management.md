# Task 05 — Unified Client Management

## Objective

Implement a vendor-independent client management layer that allows the platform to retrieve and normalize connected network clients from supported controller adapters.

For this task, implement the Omada adapter only.

Do not implement client disconnection, blocking, authorization, or other client management actions. This task is read-only.

---

## 1. Mandatory Pre-Implementation Inspection

Before writing code:

1. Read `.github/copilot-instructions.md`.
2. Inspect the existing adapter, mapper, service, API, schema, configuration, and test files.
3. Review the existing Omada API client implementation and authentication behavior.
4. Verify the connected-client endpoint using the installed Omada Controller's Online API Document.

Expected endpoint:

`GET /openapi/v1/{omadacId}/sites/{siteId}/clients`

5. Inspect the documented query parameters, pagination, response envelope, and client fields.
6. Test the endpoint against the configured Omada controller using the existing backend configuration.

### Critical verification rules

- Do not expose API keys, tokens, or credentials in terminal output or logs.
- Do not invent response fields or assume undocumented field types.
- Do not assume that HTTP 200 means the API request succeeded. Inspect the Omada `errorCode` and response message.
- Verify the required API credential permissions.
- If the endpoint returns an error, including `errorCode: -1`, stop implementation and report the exact sanitized response.
- Do not silently substitute another endpoint.
- Do not proceed with guessed mappings if the actual response cannot be verified.

Report the endpoint verification result before proceeding with implementation.

---

## 2. Client Schema

Create:

`backend/app/schemas/client.py`

Define a Pydantic `Client` model.

The model should represent common network-client information while remaining vendor-independent.

Consider these fields, but include only fields supported by the verified API response and appropriate to the common model:

- `id`: Stable client identifier.
- `name`: Client name.
- `mac_address`: Client MAC address.
- `ip_address`: Client IP address.
- `vendor`: Controller vendor.
- `connection_type`: Wireless or wired, if available.
- `status`: Connected, disconnected, or unknown.
- `site_id`: Associated site.
- `device_id`: Associated access point or network device, if available.
- `ssid`: Connected wireless network name, if available.
- `signal_strength`: Signal information, if available.
- `uptime`: Connection duration in seconds, if available.
- `download_bytes`: Download traffic, if available.
- `upload_bytes`: Upload traffic, if available.

Requirements:

- Use optional fields for information that may not be available across vendors.
- Use appropriate Python types.
- Do not fabricate default values for unavailable information.
- Keep the schema compatible with future UniFi, MikroTik, and OpenWrt adapters.
- Use a vendor-independent representation rather than exposing Omada-specific field names.

---

## 3. Adapter Interface

Modify:

`backend/app/adapters/base.py`

Extend `BaseControllerAdapter` with:

- `get_clients(site_id: str)`
- `normalize_clients(raw_clients, site_id: str)`

Requirements:

- Follow the existing `get_sites`, `get_devices`, `normalize_sites`, and `normalize_devices` conventions.
- Preserve existing abstract methods and behavior.
- Use asynchronous methods for network operations.
- Return normalized `Client` objects from the normalization method.
- Do not introduce vendor-specific logic into the base adapter.

---

## 4. Omada API Client

Modify:

`backend/app/adapters/omada/client.py`

Implement the verified connected-client retrieval endpoint.

Requirements:

- Use the existing HTTPX client and authentication implementation.
- Follow the verified endpoint and documented pagination parameters.
- Handle the actual Omada response envelope.
- Detect API-level errors even when HTTP status is 200.
- Handle missing or malformed response data safely.
- Do not expose credentials in exceptions or logs.
- Preserve existing site and device retrieval functionality.

Do not add undocumented query parameters.

---

## 5. Omada Client Mapper

Modify:

`backend/app/adapters/omada/mapper.py`

Implement:

`normalize_client(raw: dict, site_id: str) -> Client`

Requirements:

- Map only fields verified from the actual API response.
- Normalize client identifiers and MAC addresses consistently.
- Normalize available IP, connection, site, and traffic information.
- Convert connection duration to seconds only when the source format is verified.
- Represent missing optional values as `None`.
- Map unknown status values to `unknown`.
- Do not invent device associations or signal information.
- Preserve existing site and device mappings.

---

## 6. Controller Service

Modify:

`backend/app/services/controller_service.py`

Add:

`get_normalized_clients(controller_id: str, site_id: str)`

Requirements:

1. Resolve the requested controller using the existing registry.
2. Retrieve raw clients using the adapter.
3. Normalize the response using the adapter.
4. Return a list of `Client` models.
5. Preserve existing unknown-controller error handling.

---

## 7. Unified API Endpoint

Modify:

`backend/app/api/controllers.py`

Add:

`GET /api/controllers/{controller_id}/sites/{site_id}/clients`

Requirements:

- Return a list of normalized Client objects.
- Use the existing ControllerService.
- Follow existing API response conventions.
- Return HTTP 404 for unknown controllers.
- Handle upstream controller errors appropriately.
- Do not expose controller credentials or raw authentication information.

---

## 8. Tests

Create:

`backend/tests/test_unified_clients.py`

Add tests covering:

### Schema
- Valid client data.
- Optional fields.
- Missing optional information.

### Mapper
- Valid client normalization using verified response fields.
- Missing optional values.
- Unknown status values.
- MAC address handling.
- Traffic and uptime conversion where applicable.

### Adapter
- Correct endpoint construction.
- Pagination behavior.
- Successful response handling.
- API-level error handling.
- Malformed response handling.

### Service
- Successful normalized client retrieval.
- Unknown controller behavior.

### API
- Successful client endpoint.
- Empty client list.
- Unknown controller returns HTTP 404.
- Upstream API error handling.

Use mocked API responses for repeatable tests.

Do not require a physical connected client for unit tests.

---

## 9. Regression Requirements

Do not break:

- `GET /api/health`
- `GET /api/omada/sites`
- `GET /api/omada/sites/{site_id}/devices`
- `GET /api/controllers/{controller_id}/sites`
- `GET /api/controllers/{controller_id}/sites/{site_id}/devices`

Preserve the existing adapter architecture and controller registry.

Do not introduce database integration or frontend changes.

---

## 10. Verification

After implementation:

1. Run the complete backend test suite.
2. Run focused unified-client tests.
3. Run Python compilation checks.
4. Verify application imports.
5. Start the FastAPI application.
6. Test the unified client endpoint against the live Omada controller.
7. Test existing unified site and device endpoints.
8. Confirm unknown-controller behavior.
9. Confirm credentials are not exposed.

Report the actual results.

If the controller has no connected clients, an empty list is acceptable, provided the live API request succeeds.

---

## 11. Completion Report

Provide:

- Files created.
- Files modified.
- Client schema fields implemented.
- Verified Omada endpoint and pagination behavior.
- Actual response fields mapped.
- Test results.
- Live API results.
- Known limitations.
- Any mappings that remain unverified.

Do not claim that live client retrieval works unless the controller API request has been successfully verified.

## Scope Restrictions

- Omada adapter only.
- Read-only client retrieval.
- No frontend.
- No database.
- No client disconnection.
- No client blocking.
- No authentication or authorization actions.
- No unrelated refactoring.
