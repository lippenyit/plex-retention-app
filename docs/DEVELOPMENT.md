# Development Guidelines for AI-Assisted Projects

## 1. Purpose

This document defines general development rules, architectural expectations, folder structure conventions, and technology preferences for software projects generated or maintained by AI agents.

The goal is to keep projects understandable, maintainable, testable, and easy to extend. These rules are intentionally generic and should be reusable across different project types.

Unless a project-specific instruction explicitly overrides this document, the rules below should be followed.

---

## 2. General Principles

The project must be structured clearly and consistently. Code should be easy to navigate, easy to test, and easy to modify.

Prefer simple, explicit solutions over overly clever abstractions. Avoid unnecessary complexity, hidden behavior, and large monolithic files.

Every important technical decision should be reflected in the structure of the codebase. The folder layout should make it obvious where business logic, API endpoints, configuration, database access, frontend components, tests, and deployment files belong.

Code should be written in English. This includes identifiers, comments, log messages, user-facing technical messages, documentation, commit messages, and test names.

The project should be designed so that another developer or AI agent can continue the work without needing hidden context.

---

## 3. Preferred Technology Stack

### Backend

The preferred backend language is **Python**.

Recommended backend technologies:

- Python 3.11 or newer
- FastAPI for HTTP APIs
- Pydantic for data validation and settings models
- SQLAlchemy or SQLModel for database access
- Alembic for database migrations
- PostgreSQL as the preferred production database
- SQLite may be used for local development or simple single-user tools
- Pytest for testing
- Uvicorn or Gunicorn/Uvicorn for serving the backend

For background jobs, use a simple scheduler first if the project is small. For larger projects, use Celery, Dramatiq, RQ, or another explicit task queue.

### Frontend

The preferred frontend technology is **React**.

Recommended frontend technologies:

- React
- TypeScript
- Vite
- React Router
- TanStack Query for API state management
- A component library such as shadcn/ui, MUI, or another project-approved UI framework
- Tailwind CSS when appropriate
- Zod for frontend validation if needed
- Vitest for frontend unit tests
- Playwright for end-to-end tests

The frontend should not contain backend business logic. It should call backend APIs and display or edit state through clear data models.

### Deployment

The preferred deployment model is container-based.

Recommended technologies:

- Docker
- Docker Compose for local and small production deployments
- Environment variables for runtime configuration
- Reverse proxy support where applicable
- Healthcheck endpoints
- Persistent volumes for application data
- Separate containers for backend, frontend, database, workers, and supporting services when needed

---

## 4. Repository Structure

A typical full-stack project should use the following structure:

```text
project-root/
  README.md
  DEVELOPMENT.md
  CHANGELOG.md
  .env.example
  .gitignore
  docker-compose.yml
  docker-compose.override.yml
  docs/
  backend/
  frontend/
  scripts/
  tests/
  deploy/
````

Not every project needs every folder, but the structure should remain predictable.

---

## 5. Root-Level Files

### README.md

The README should explain what the project does and how to run it.

It should include:

```text
Project name
Short description
Main features
Technology stack
Local development setup
Configuration instructions
How to run tests
How to build and deploy
Known limitations
```

### DEVELOPMENT.md

This file should contain project-specific development notes.

It may include:

```text
Architecture decisions
Local workflow
API conventions
Database notes
Testing strategy
Coding rules
Known technical debt
```

### CHANGELOG.md

The changelog should record meaningful changes between versions.

Use a simple format:

```text
## Unreleased

### Added
### Changed
### Fixed
### Removed
```

### .env.example

Every required environment variable must be listed in `.env.example`.

Never commit real secrets, tokens, passwords, private keys, production URLs, or credentials.

Example:

```env
APP_ENV=development
LOG_LEVEL=info
DATABASE_URL=postgresql+psycopg://user:password@db:5432/app
SECRET_KEY=change-me
```

---

## 6. Backend Structure

The backend should be organized by responsibility, not randomly by file growth.

Recommended structure:

```text
backend/
  pyproject.toml
  app/
    __init__.py
    main.py
    config.py
    logging.py
    api/
      __init__.py
      routes/
        __init__.py
        health.py
    core/
      __init__.py
    models/
      __init__.py
    schemas/
      __init__.py
    services/
      __init__.py
    repositories/
      __init__.py
    db/
      __init__.py
      session.py
      migrations/
    workers/
      __init__.py
    integrations/
      __init__.py
    utils/
      __init__.py
  tests/
    unit/
    integration/
```

### backend/app/main.py

Application entry point.

It should:

```text
Create the FastAPI app
Register routers
Register middleware
Register exception handlers
Expose healthcheck endpoints
```

It should not contain business logic.

### backend/app/config.py

Centralized application configuration.

Use Pydantic settings or a similar typed configuration system.

Configuration should come from environment variables and should be validated at startup.

### backend/app/api/

Contains HTTP API routing.

API route handlers should be thin. They should:

```text
Validate request input
Call service-layer functions
Return response models
Handle expected HTTP-level errors
```

They should not contain complex business logic.

### backend/app/services/

Contains business logic.

Services coordinate repositories, integrations, validation rules, external APIs, background jobs, and domain behavior.

Most application decisions should live here.

### backend/app/repositories/

Contains database access logic.

Repositories should encapsulate SQL queries and persistence operations.

API routes should not directly perform complex database operations.

### backend/app/models/

Contains database models.

For SQLAlchemy or SQLModel projects, ORM models belong here.

### backend/app/schemas/

Contains API request and response schemas.

Use Pydantic models for:

```text
Request validation
Response serialization
Internal DTOs when useful
```

Keep API schemas separate from database models unless the project is intentionally small.

### backend/app/integrations/

Contains clients for external systems.

Examples:

```text
Third-party APIs
Authentication providers
Payment systems
File storage
Message queues
Media servers
Notification systems
```

Integration code should be isolated so it can be mocked in tests.

### backend/app/workers/

Contains background job definitions and scheduled task logic.

Long-running jobs should not be placed inside API route handlers.

### backend/app/utils/

Contains small, generic helper functions.

Avoid turning `utils` into a dumping ground. If a helper becomes domain-specific, move it into the correct service, integration, or module.

---

## 7. Frontend Structure

Recommended React structure:

```text
frontend/
  package.json
  vite.config.ts
  tsconfig.json
  index.html
  src/
    main.tsx
    App.tsx
    routes/
    pages/
    components/
    features/
    hooks/
    api/
    lib/
    types/
    styles/
    assets/
    tests/
```

### frontend/src/pages/

Page-level components mapped to routes.

Pages should compose features and components. They should not contain large business logic blocks.

### frontend/src/components/

Reusable UI components.

Components in this folder should be generic and not tightly coupled to one business feature.

Examples:

```text
Button wrappers
Layout components
Dialog components
Tables
Forms
Status badges
Empty states
```

### frontend/src/features/

Feature-specific frontend logic.

Each larger feature may have its own folder:

```text
features/
  users/
    components/
    hooks/
    api.ts
    types.ts
  settings/
    components/
    hooks/
    api.ts
    types.ts
```

This keeps feature code close together and prevents the project from becoming a flat collection of unrelated files.

### frontend/src/api/

Contains API client configuration and shared request helpers.

Example responsibilities:

```text
HTTP client setup
Authentication headers
Error handling
Generated API clients
Shared fetch helpers
```

### frontend/src/hooks/

Reusable React hooks.

Feature-specific hooks should usually stay inside `features/<feature>/hooks/`.

### frontend/src/lib/

Generic frontend utilities.

Examples:

```text
Date formatting
String formatting
Local storage helpers
Permission helpers
Validation helpers
```

### frontend/src/types/

Shared TypeScript types.

Prefer generated API types when available.

---

## 8. API Design Rules

APIs should be explicit, predictable, and versionable.

Recommended base structure:

```text
/api/v1/...
```

Use REST-style conventions unless the project has a clear reason to use GraphQL or another API style.

Recommended HTTP method usage:

```text
GET     Read data
POST    Create or trigger an action
PUT     Replace an entity
PATCH   Partially update an entity
DELETE  Delete an entity
```

Use consistent response formats.

Error responses should be structured and machine-readable.

Example:

```json
{
  "error": {
    "code": "resource_not_found",
    "message": "The requested resource was not found.",
    "details": {}
  }
}
```

Avoid returning raw stack traces or internal exception details to clients.

---

## 9. Database Rules

Database access should be explicit and migration-based.

Use migrations for all schema changes.

Do not manually modify production database schema without recording the change in migrations.

Recommended rules:

```text
Use clear table names
Use explicit primary keys
Use indexes for frequently queried fields
Use foreign keys where appropriate
Use created_at and updated_at timestamps for important entities
Avoid storing secrets in plain text
Avoid business logic hidden in database triggers unless explicitly documented
```

For PostgreSQL, prefer timezone-aware timestamps.

---

## 10. Configuration and Secrets

Configuration must be externalized.

Do not hardcode environment-specific values in source code.

Use environment variables for:

```text
Database URLs
API tokens
Secrets
Hostnames
Ports
Feature flags
Log levels
External service URLs
```

All required configuration values must be documented in `.env.example`.

Secrets must never be committed to the repository.

---

## 11. Logging

Applications should use structured, meaningful logging.

Logs should help diagnose production issues without exposing sensitive data.

Log important events:

```text
Application startup
Configuration validation failures
External API failures
Background job execution
Security-relevant events
Data import/export operations
Deletion or destructive actions
```

Avoid logging:

```text
Passwords
Tokens
Private keys
Full personal datasets
Unnecessary request bodies
Sensitive headers
```

Use log levels consistently:

```text
DEBUG: Detailed developer diagnostics
INFO: Normal operational events
WARNING: Unexpected but recoverable situations
ERROR: Failed operations requiring attention
CRITICAL: Severe application failure
```

---

## 12. Error Handling

Errors should be handled deliberately.

Do not silently ignore exceptions.

Expected errors should be converted into clear application-level responses.

Unexpected errors should be logged with enough context to debug them.

Backend services should raise meaningful domain exceptions instead of generic exceptions where useful.

Frontend should display clear user-facing error messages and avoid exposing raw backend traces.

---

## 13. Testing Rules

Every project should have automated tests appropriate to its size.

Backend tests should use Pytest.

Recommended backend test categories:

```text
Unit tests for pure logic
Service tests for business behavior
Repository tests for database access
API tests for HTTP endpoints
Integration tests for external workflows
```

Frontend tests should use Vitest and/or Playwright where appropriate.

Recommended frontend test categories:

```text
Component tests
Hook tests
API client tests
End-to-end tests for critical user flows
```

Tests should be deterministic. Avoid tests that depend on real external services unless they are explicitly marked as integration tests.

Use fixtures and mocks for external APIs.

---

## 14. Code Style

Code should be clean, explicit, and readable.

Python rules:

```text
Use type hints
Use ruff or similar linting
Use black-compatible formatting
Prefer pathlib over raw string path manipulation
Prefer dataclasses or Pydantic models for structured data
Avoid global mutable state
Keep functions small and focused
```

TypeScript rules:

```text
Use strict TypeScript settings
Avoid any unless justified
Use clear component props
Keep components small
Separate data fetching from presentation where practical
Prefer typed API responses
```

Naming rules:

```text
Use descriptive names
Avoid unexplained abbreviations
Use consistent terminology across backend and frontend
Use English for all identifiers and comments
```

---

## 15. Documentation Rules

Documentation should be kept close to the code.

Every project should document:

```text
How to run locally
How to configure the application
How to run tests
How to deploy
Important architectural decisions
External dependencies
Background jobs
Data retention or deletion behavior
```

Complex modules should contain short comments explaining why something is done, not just what it does.

Avoid excessive comments that repeat obvious code.

---

## 16. Security Rules

Security-sensitive behavior must be explicit.

Minimum expectations:

```text
Validate all external input
Use parameterized database queries
Avoid shell execution where possible
Sanitize file paths
Restrict filesystem access
Use least-privilege credentials
Protect destructive operations
Use authentication for admin interfaces
Use HTTPS in production
Avoid exposing internal services publicly
```

Destructive operations such as deletion, overwriting files, or irreversible data changes should support dry-run mode where practical.

Admin interfaces should require authentication unless the project is explicitly local-only and protected by other means.

---

## 17. File and Filesystem Safety

Any project that reads, writes, moves, or deletes files must implement filesystem safety rules.

Recommended rules:

```text
Use allowlisted root directories
Resolve paths before operating on them
Reject paths outside allowed roots
Avoid following unsafe symlinks
Log destructive actions
Prefer quarantine or backup before permanent deletion
Support dry-run mode for destructive operations
```

Never allow user input to directly construct unrestricted filesystem paths.

---

## 18. Background Jobs and Scheduling

Scheduled jobs should be observable and configurable.

Each job should have:

```text
Name
Description
Schedule
Last run timestamp
Next run timestamp if applicable
Status
Duration
Result summary
Error details if failed
```

Jobs should be safe to retry where possible.

Long-running jobs should not block API requests.

---

## 19. Admin Interfaces

If a project includes an admin interface, it should be simple, clear, and safe.

Admin interfaces should expose:

```text
Current system status
Configuration
Recent activity
Logs or run history
Manual actions
Dry-run previews for destructive operations
```

Dangerous actions should require confirmation.

The UI should explain why an item is in a certain state, especially when automation is involved.

---

## 20. Docker and Deployment Rules

Containerized projects should be easy to run locally.

Docker images should:

```text
Use minimal base images where practical
Avoid running as root when possible
Declare required environment variables
Expose only necessary ports
Use persistent volumes for state
Include healthchecks where useful
```

Docker Compose should separate services clearly:

```text
backend
frontend
database
worker
scheduler
reverse proxy
```

Development and production settings should not be mixed carelessly.

Use `.env` files for local development, but never commit real `.env` files.

---

## 21. Observability

Applications should provide basic observability.

Recommended features:

```text
Healthcheck endpoint
Version endpoint
Structured logs
Job history
Error reporting
Metrics where useful
```

A typical backend should expose:

```text
GET /health
GET /version
```

The health endpoint should be lightweight and should not perform expensive checks.

---

## 22. Versioning

Use semantic versioning where practical:

```text
MAJOR.MINOR.PATCH
```

Meaning:

```text
MAJOR: Breaking changes
MINOR: New backward-compatible features
PATCH: Bug fixes
```

The application version should be visible in logs, admin UI, and `/version` endpoint when applicable.

---

## 23. AI Agent Development Rules

When an AI agent modifies the project, it should follow these rules:

```text
Read existing project structure before adding files
Prefer extending existing patterns over introducing new ones
Do not create duplicate systems for the same purpose
Do not hardcode secrets or local-only paths
Keep changes small and coherent
Update documentation when behavior changes
Add or update tests for non-trivial logic
Avoid large rewrites unless explicitly requested
Explain important architectural changes in comments or documentation
```

The AI agent should not assume missing requirements silently. If a decision is necessary, it should choose the safest reasonable default and document the assumption.

For destructive operations, the default must be safe:

```text
Dry-run first
Require explicit enablement
Log all affected resources
Prefer reversible actions
```

---

## 24. Preferred Development Workflow

Recommended workflow:

```text
1. Understand the requirement
2. Identify affected modules
3. Make the smallest coherent change
4. Add or update tests
5. Run formatting and linting
6. Run tests
7. Update documentation
8. Summarize what changed
```

Do not mix unrelated changes in the same implementation step.

---

## 25. Quality Checklist

Before considering a task complete, verify:

```text
The code runs
The project structure remains clean
Configuration is documented
No secrets are committed
Errors are handled clearly
Logs are meaningful
Tests were added or updated where appropriate
Documentation was updated if behavior changed
Docker/local run instructions still work
Destructive actions are protected
```

---

## 26. Default Architectural Preference

For most full-stack applications, prefer this architecture:

```text
React frontend
FastAPI backend
PostgreSQL database
Docker Compose deployment
Typed API models
Service-layer business logic
Repository-layer database access
Environment-based configuration
Automated tests
Admin UI for operational settings
```

This architecture should be treated as the default unless the project has a strong reason to use a different approach.


Persze, ezt illeszd be külön szakaszként:

---

## 27. File Headers and Comments

All source files must be properly commented. Every non-trivial function, class, module, configuration block, and important implementation decision should include clear English comments explaining its purpose and behavior. Comments should explain why something exists or why a decision was made, not merely repeat what the code already says. Every source file must start with the following header format, using the actual creation date of the file:

```text
# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Description...
```

The `Description` section must briefly explain the purpose of the file, its main responsibilities, and any important notes needed by future developers or AI agents.

---

## 28. AI Agent Identity Rules

An AI agent must not insert itself into the project in any form.

This means:

```text
No co-author lines in commit messages (e.g. Co-Authored-By: Claude ...)
No AI tool names, model names, or assistant references in commit messages
No "generated by", "created by AI", or similar attributions in comments
No AI identity markers in documentation or README files
No branding, signatures, or attribution in any source file, config, or script
```

All work contributed via an AI agent is the sole work of the project owner.
The agent is a tool, not a collaborator, and must not represent itself as one.

---

## 29. Final Rule

The codebase should be boring in the best possible way.

A new developer or AI agent should be able to open the repository, understand the structure, run the project, make a safe change, test it, and deploy it without needing hidden knowledge.

