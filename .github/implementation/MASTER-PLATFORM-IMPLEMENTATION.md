# Central WiFi Management Platform
## Master Implementation Specification

**Objective:** Complete the existing project into a functional, extensible, multi-vendor centralized WiFi management platform.

**Development approach:** One comprehensive implementation effort, followed by integrated review and testing. Do not stop after completing individual modules or merely produce implementation plans.

---

## 1. Project Context

The existing project already contains:

- FastAPI backend.
- Omada controller integration.
- Vendor adapter architecture.
- Controller registry and service layer.
- Unified site management.
- Unified device management.
- Unified client management.
- Pydantic schemas.
- Backend unit tests.
- Copilot project instructions.

Existing implementation must be inspected before making changes.

### Technology stack

- Backend: Python 3.12+, FastAPI, HTTPX, Pydantic.
- Frontend: React, Vite, TypeScript, Tailwind CSS.
- Database: PostgreSQL.
- ORM and migrations: SQLAlchemy and Alembic.
- API communication: REST.
- Controller integration: Modular vendor adapters.

Do not migrate the existing backend to another framework or language.

---

## 2. Development Rules

1. Preserve working functionality from the existing implementation.
2. Inspect existing source code before modifying it.
3. Reuse existing schemas, services, adapters and endpoints where appropriate.
4. Keep vendor-specific communication inside vendor adapters.
5. Keep the main application and API vendor-independent.
6. Use asynchronous network operations where appropriate.
7. Use type hints and validated schemas.
8. Never expose controller credentials or API keys to the frontend.
9. Never fabricate API responses, device status or monitoring information.
10. Do not create fake implementations merely to make a feature appear complete.
11. Implement proper error handling, validation and loading states.
12. Avoid unrelated rewrites and unnecessary dependencies.
13. Add automated tests for new functionality.
14. Maintain backward compatibility with existing working API endpoints.
15. Document functionality that cannot be verified without physical hardware or vendor access.

Copilot must work through the implementation areas below as one coordinated development effort.

---

## 3. Controller Management

Develop a persistent controller management system.

Required functionality:

- Register a controller.
- View registered controllers.
- Edit controller information.
- Enable and disable controllers.
- Delete controllers safely.
- Store vendor type, controller name, address, connection settings and status.
- Protect credentials and sensitive configuration.
- Test controller connectivity.
- Support multiple controllers from different vendors.
- Associate controllers with organizations.

Controller configuration must be stored securely in the backend.

Do not expose passwords, API keys, tokens or private connection information through API responses.

---

## 4. Multi-Vendor Adapter Architecture

Build on the existing BaseControllerAdapter and ControllerRegistry.

Initial vendor targets:

1. TP-Link Omada.
2. Ubiquiti UniFi.
3. MikroTik.
4. OpenWrt.

The architecture must support adding future vendors without rewriting the core application.

Define common adapter capabilities for:

- Controller health.
- Site retrieval.
- Device retrieval.
- Client retrieval.
- Monitoring.
- Wireless information.
- Supported device management operations.

Implement vendor-specific integrations only when their actual API capabilities and authentication requirements can be established.

Do not pretend that all vendors support identical operations.

Use explicit capability reporting so the frontend can identify which features are supported by each controller.

### Omada

Treat the existing Omada integration as the initial reference implementation.

Preserve existing verified endpoints and functionality.

Investigate actual API endpoints before adding new operations.

### Other vendors

Build the adapter structure and implement integrations using verified vendor APIs and authentication methods.

If a vendor integration cannot be fully verified, clearly document its missing requirements and do not return fabricated live data.

---

## 5. Unified Site Management

Complete and integrate site management.

Required functionality:

- List sites per controller.
- Display site information.
- Associate sites with their controllers and organizations.
- Provide consistent site identifiers.
- Support site-level device and client retrieval.
- Provide site-level summaries.

Preserve the existing unified site API.

---

## 6. Unified Device Management

Complete device inventory and management.

Required information where available:

- Device name.
- Device model.
- Vendor.
- Device type.
- MAC address.
- IP address.
- Firmware version.
- Online/offline status.
- Uptime.
- Associated controller.
- Associated site.
- Last seen or last updated timestamp.

Required functionality:

- Centralized device inventory.
- Filter by vendor, controller, site, type and status.
- Search devices.
- View device details.
- Display supported device capabilities.
- Provide vendor-specific operations only when verified and supported.

Do not assume missing vendor fields.

---

## 7. Unified Client Management

Complete centralized client management.

Required information where available:

- Client name.
- MAC address.
- IP address.
- Connection type.
- Connected SSID.
- Associated site.
- Associated access point.
- Connection status.
- Signal strength.
- Connection duration.
- Traffic information.

Required functionality:

- List connected clients.
- Search clients.
- Filter by controller and site.
- View client details.
- Show client connection summaries.
- Display optional metrics when supported by the vendor.

Do not invent missing client information.

---

## 8. Unified Monitoring

Build a common monitoring layer covering:

### Controller health

- Controller availability.
- Connection health.
- Last successful communication.
- Monitoring timestamp.
- Connection errors where available.

### Device monitoring

- Online/offline status.
- Device availability.
- Device status summaries.
- Last updated or last seen information.

### Client monitoring

- Connected client counts.
- Client connection summaries.
- Counts by site and controller.

### Site monitoring

- Total devices.
- Online devices.
- Offline devices.
- Unknown-status devices.
- Connected clients.
- Monitoring summary per site.

### Data freshness

Every monitoring response must identify when the information was collected.

Distinguish between:

- Current live data.
- Cached data.
- Stale data.
- Unavailable data.

Do not report stale information as live information.

### Monitoring API

Implement vendor-independent monitoring endpoints.

Keep monitoring read-only initially.

Historical metrics and alerting can be added as extensions, but do not let them prevent completion of the core monitoring system.

---

## 9. Wireless Management

Develop the wireless information and management foundation.

Required functionality where supported:

- List wireless networks and SSIDs.
- Display SSID information.
- Associate wireless networks with sites and controllers.
- Display security information without exposing secrets.
- Show wireless network status.
- Display available radio and wireless information.
- Provide supported wireless configuration operations.

Configuration changes must be validated and performed through the appropriate vendor adapter.

Do not expose unsupported controls.

Require appropriate authorization for operations that modify controller configuration.

---

## 10. Database and Persistence

Implement PostgreSQL integration.

Use SQLAlchemy and Alembic.

Design a maintainable data model for:

- Organizations.
- Users.
- Roles and permissions.
- Controllers.
- Encrypted controller credentials or secure credential references.
- Sites.
- Device inventory and metadata.
- Monitoring records where appropriate.
- Application settings.

Requirements:

- Proper primary and foreign keys.
- Database constraints.
- Indexes for commonly queried fields.
- Migration support.
- Connection management.
- Environment-based configuration.
- Safe handling of database errors.

Avoid storing unnecessary duplicate vendor data.

Preserve the ability to retrieve live information from controllers while storing application configuration and appropriate historical information.

Never commit real database credentials.

---

## 11. Authentication and Authorization

Implement secure application authentication.

Required foundation:

- Login and logout.
- Password hashing.
- Session or token-based authentication.
- Protected API endpoints.
- Role-based access control.
- Organization-level data isolation.
- Backend authorization checks.

Initial roles should support:

- Platform administrator.
- Organization administrator.
- Organization operator.
- Read-only viewer.

Do not rely on frontend restrictions alone.

Users must not access another organization's controllers, devices, clients or monitoring data.

---

## 12. Multi-Organization Architecture

Prepare the platform for multi-organization SaaS operation.

Required functionality:

- Create and manage organizations.
- Associate users with organizations.
- Associate controllers with organizations.
- Enforce organization-level data isolation.
- Apply role-based permissions.
- Prevent cross-organization access.

The architecture must support multiple organizations using the same application without exposing one organization's data to another.

Keep platform-level administration separate from organization-level administration.

---

## 13. Frontend Dashboard

Build the React, Vite and Tailwind CSS frontend and integrate it with the backend.

The frontend must be a functional application, not just static mockups.

### Main navigation

Implement the following modules:

1. Overview.
2. Controllers.
3. Devices.
4. Clients.
5. Wireless.
6. Monitoring.
7. Settings.

### Overview

Display:

- Controller count.
- Controller health.
- Total devices.
- Online devices.
- Offline devices.
- Connected clients.
- Site summaries.
- Relevant monitoring information.

Dashboard values must come from real backend API responses.

### Controllers

- Controller inventory.
- Add controller.
- Edit controller.
- Controller details.
- Connection testing.
- Controller status.

### Devices

- Device inventory.
- Search and filters.
- Device details.
- Status indicators.
- Controller and site associations.

### Clients

- Connected client inventory.
- Search and filters.
- Client details.
- Connection information.

### Wireless

- Wireless network inventory.
- SSID information.
- Site and controller associations.
- Supported configuration controls.

### Monitoring

- Controller health.
- Device status.
- Client counts.
- Site summaries.
- Data freshness indicators.

### Settings

- Application settings.
- User management.
- Organization management.
- Roles and permissions where authorized.

### Frontend requirements

- Responsive layout.
- Consistent design system.
- Reusable components.
- Clear navigation.
- Loading states.
- Empty states.
- Error states.
- Form validation.
- Confirmation for destructive operations.
- Proper API error handling.
- No hardcoded production dashboard values.

---

## 14. API Design

Maintain a consistent vendor-independent API structure.

Organize endpoints logically around:

- Authentication.
- Organizations.
- Users.
- Controllers.
- Sites.
- Devices.
- Clients.
- Monitoring.
- Wireless.
- Settings.

Requirements:

- Consistent response structures.
- Proper HTTP status codes.
- Pagination for inventory endpoints.
- Search and filtering.
- Input validation.
- Clear error responses.
- Authentication and authorization.
- API documentation through OpenAPI.

Preserve existing working legacy Omada endpoints where practical.

---

## 15. Testing and Quality Assurance

Develop and maintain automated tests throughout implementation.

### Backend

- Unit tests.
- Adapter tests.
- Service tests.
- API tests.
- Database tests.
- Authentication tests.
- Authorization tests.
- Organization isolation tests.
- Monitoring tests.

### Frontend

- Component tests.
- API integration tests.
- Form validation tests.
- Navigation tests.
- Loading and error state tests.

### Integration

Verify:

- Controller registration.
- Controller connectivity.
- Site retrieval.
- Device retrieval.
- Client retrieval.
- Monitoring endpoints.
- Wireless information.
- Database persistence.
- Authentication.
- Organization isolation.
- Frontend/backend integration.

Do not treat an empty inventory as a failed API if the controller legitimately has no adopted devices or connected clients.

Clearly distinguish between successful empty responses and failed integrations.

---

## 16. Documentation

Maintain project documentation.

Update or create:

- Project README.
- Architecture documentation.
- Database documentation.
- API documentation.
- Controller integration documentation.
- Installation and configuration guide.
- Environment variable example.
- Development instructions.
- Testing instructions.
- Known limitations.

Update the existing setup log with actual implementation milestones and verified outcomes.

Never document unverified functionality as completed.

---

## 17. Implementation Execution Instructions

Copilot Agent must follow this execution process:

### Stage A — Inspect

Inspect the complete existing project, including:

- Existing source files.
- Existing API routes.
- Schemas.
- Services.
- Adapters.
- Tests.
- Environment configuration.
- Copilot instructions.
- Existing documentation.

Identify what already works and what remains missing.

Do not recreate completed functionality.

### Stage B — Design integration

Establish the necessary database models, backend services, API structure, adapter capabilities and frontend architecture.

Keep implementation consistent with the existing project.

### Stage C — Implement

Implement the complete platform across the development areas in this document.

Work through internal implementation stages as needed, but do not stop after producing a plan or completing only the first module.

Integrate the backend, database and frontend.

### Stage D — Test and improve

Run the existing test suite and all new tests.

Fix regressions and implementation errors.

Run compilation, type checking and frontend build checks.

Verify live controller integration where the environment permits.

### Stage E — Document

Update documentation to reflect actual implementation.

Record:

- Completed functionality.
- Test results.
- Verified integrations.
- Unverified functionality.
- Remaining limitations.
- Required external configuration.

### Stage F — Final report

At the end, provide a clear report containing:

1. Modules implemented.
2. Existing modules preserved.
3. New and modified files.
4. Database changes and migrations.
5. API endpoints added.
6. Frontend functionality implemented.
7. Automated test results.
8. Live integration results.
9. Known limitations.
10. Remaining work, if any.

Do not claim completion of functionality that has not been implemented and verified.

---

## 18. Definition of Done

The platform is considered ready for final review when:

- Existing functionality remains operational.
- The backend supports the unified platform architecture.
- PostgreSQL persistence is integrated.
- Controller management works.
- Vendor adapter architecture supports the intended vendors.
- Unified site, device and client management work.
- Unified monitoring works.
- Wireless information and supported operations are integrated.
- Authentication and authorization work.
- Organization-level isolation is enforced.
- Frontend modules communicate with the actual backend.
- Automated tests pass.
- Build and compilation checks pass.
- Documentation reflects the actual implementation.

Where external hardware or credentials are unavailable, the implementation must clearly identify the verification limitation.

**Final instruction:** Implement the complete platform described in this document as one coordinated development effort. Do not arbitrarily split the work into separate user-requested tasks. Continue through the internal implementation stages until the available environment's execution limits are reached or the implementation and verification are complete. Never sacrifice correctness, security or working functionality for speed.