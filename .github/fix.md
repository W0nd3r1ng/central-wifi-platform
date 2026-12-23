
# Fix Database-Driven Controller Adapter Registration

## Objective
Connect persistent controller records to the vendor adapter architecture.

Currently:
- Controller records are stored in the database.
- OmadaClient is hardcoded in controller_registry.py under ID "omada".
- Registered controllers use their database IDs, e.g. "omada-local".
- OmadaClient reads connection details from global settings instead of individual controller records.
- Controller health testing therefore fails with "Controller adapter is not registered."

Implement a proper database-driven adapter lifecycle.

## 1. Controller Adapter Factory

Create or refactor a centralized adapter factory that:

- Receives a Controller database record.
- Checks whether the controller is enabled.
- Identifies the vendor.
- Decrypts credentials using decrypt_credentials().
- Parses connection_settings JSON.
- Builds the appropriate vendor adapter.
- Uses the controller's actual database ID.
- Passes address, credentials, SSL verification and connection settings into the adapter.
- Rejects unsupported or incomplete configurations with clear errors.

Never expose decrypted credentials in API responses, logs, or exceptions.

## 2. Omada Adapter

Refactor OmadaClient to support controller-specific configuration.

It must accept:
- base_url from Controller.address
- API key from decrypted Controller.credentials_encrypted
- Omada controller ID from connection_settings.omada_id
- SSL verification from Controller.verify_ssl

Preserve the existing Omada API endpoints, headers, pagination, normalization and error handling.

Preserve backward compatibility for the existing legacy Omada API routes that still use global environment settings.

Do not break the existing working Omada integration.

## 3. Registry and Controller Service

Refactor ControllerRegistry and ControllerService so adapters are resolved using actual database controller IDs.

Requirements:
- No hardcoded controller ID such as "omada".
- Dynamically resolve adapters from database records.
- Support multiple controllers from the same vendor with different credentials and addresses.
- Reuse adapters safely where appropriate.
- Invalidate or refresh cached adapters when controller settings, credentials, enabled status, or vendor change.
- Remove cached adapters when controllers are deleted.
- Ensure disabled controllers cannot be used.

Inspect every existing ControllerService call site and update its database dependency consistently.

## 4. API Integration

Update all relevant endpoints to use the database-driven adapter lifecycle:

- POST /api/controllers/{id}/test
- GET /api/controllers/{id}/sites
- GET /api/controllers/{id}/sites/{site_id}/devices
- GET /api/controllers/{id}/sites/{site_id}/clients
- Wireless endpoints where adapter resolution is used.
- Monitoring overview and controller health checks.

Maintain existing authentication and organization authorization.

Update controller status, last_error and last_successful_communication appropriately after health checks.

Do not mark a controller healthy unless its actual vendor API health check succeeds.

## 5. Multi-Vendor Architecture

Keep the adapter factory extensible for:
- Omada
- UniFi
- MikroTik
- OpenWrt

Do not fabricate integrations for vendors whose APIs are not implemented.

Unsupported vendors must return an accurate unsupported status.

## 6. Security and Data Integrity

- Continue encrypting credentials at rest.
- Decrypt credentials only inside the backend adapter creation flow.
- Never return credentials in ControllerOut.
- Never log API keys, passwords, tokens or decrypted connection data.
- Preserve organization isolation and RBAC.
- Avoid exposing internal exceptions to API clients.

## 7. Tests

Add or update automated tests covering:

1. Dynamic registration of controller ID "omada-local".
2. Successful adapter construction from a database record.
3. Correct decryption of stored credentials.
4. Controller-specific address and SSL settings.
5. Two Omada controllers with different credentials.
6. Health check through the registered database controller.
7. Sites, devices and clients through the correct adapter.
8. Disabled controller rejection.
9. Unsupported vendor handling.
10. Adapter cache refresh after controller updates.
11. Adapter cleanup after controller deletion.
12. Existing legacy Omada integration remains functional.

Run the complete backend test suite.

## 8. Completion Requirements

- Preserve existing frontend and API functionality.
- Do not introduce unrelated feature changes.
- Do not fabricate vendor capabilities.
- Update documentation if the architecture changes.
- Report files changed, architecture implemented, tests executed and results.
- Identify any remaining limitations honestly.

Implement the complete integration, not just a proposed plan.
