# Central WiFi Management Platform — Copilot Instructions

## 1. Project Overview

Build a centralized, multi-vendor WiFi management platform that allows administrators to manage network infrastructure from different vendors through one unified interface.

Supported and planned vendors:
- TP-Link Omada
- Ubiquiti UniFi
- MikroTik
- OpenWrt

The platform should eventually support multiple organizations and centralized SaaS management.

## 2. Technology Stack

### Backend
- Python 3.12+
- FastAPI
- HTTPX for external controller API communication
- Pydantic for validation and data schemas
- Pydantic Settings for configuration
- SQLAlchemy for future database integration
- MySQL as the planned application database

### Frontend
- React
- JavaScript
- Vite
- Tailwind CSS

### Infrastructure
- Ubuntu Server 24.04
- Omada Network Application
- VMware for the current development environment

## 3. Architecture Principles

Use a modular, vendor-independent architecture.

Each network vendor must have its own adapter.

The core platform must not depend on vendor-specific response structures.

Vendor adapters are responsible for:
- Authentication
- Controller communication
- Retrieving sites
- Retrieving devices
- Retrieving clients
- Retrieving network information
- Normalizing vendor-specific responses

The platform should expose consistent API responses regardless of the underlying vendor.

Use shared schemas for common entities such as:
- Device
- Site
- Client
- Network
- Controller

Avoid placing vendor-specific implementation logic inside shared platform modules.

## 4. Coding Standards

- Use asynchronous functions for network operations.
- Use type hints wherever practical.
- Use Pydantic models for structured API data.
- Keep modules focused on one responsibility.
- Use clear, descriptive names.
- Avoid unnecessary dependencies.
- Avoid duplicated implementation logic.
- Handle errors explicitly.
- Keep functions small and maintainable.

## 5. Security Requirements

- Never expose controller API keys or passwords to the frontend.
- Never hardcode credentials.
- Store secrets in environment variables.
- Never overwrite `.env` with generated example configurations.
- Do not log authentication tokens or sensitive information.
- Use HTTPS certificate verification in production.
- Keep controller communication on the backend.

## 6. Development Rules

Before implementing a task:

1. Inspect the existing project structure.
2. Read the relevant existing source files.
3. Understand current implementations and dependencies.
4. Reuse existing components where appropriate.
5. Avoid replacing working functionality unnecessarily.

During implementation:

1. Make only changes required by the task.
2. Preserve existing API routes unless explicitly instructed otherwise.
3. Avoid creating duplicate modules or schemas.
4. Keep the architecture extensible for additional vendors.
5. Do not introduce unrelated features.

After implementation:

1. Check imports and type consistency.
2. Run appropriate tests or validation.
3. Report every modified or created file.
4. Explain important implementation decisions.
5. Report any incomplete work or assumptions.
6. Never claim tests passed unless they were actually executed.

## 7. Project Priorities

Development should proceed in this general order:

1. Backend architecture and vendor adapters.
2. Unified data schemas and normalization.
3. Site and device management.
4. Client management.
5. Controller monitoring.
6. Database and persistent configuration.
7. Frontend dashboard.
8. Multi-organization support.
9. Additional vendor integrations.

## 8. Important Instruction

Do not redesign or rewrite the existing application without explicit authorization.

Treat existing working Omada integration as a baseline that must be preserved.

All new vendor integrations must follow the same platform architecture.