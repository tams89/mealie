# Analysis Log

## 1. Project Overview

- **Type**: Backend API (FastAPI) + Frontend SPA (Nuxt/Vue).
- **Goal**: Migrate Backend from Python to C# .NET 10.
- **Database**: Supports SQLite and PostgreSQL. Uses SQLAlchemy (ORM) and Alembic (Migrations).
- **Frontend Contract**: The Frontend expects specific JSON structures (camelCase keys, usually) and HTTP status codes. This contract must be preserved strictly.

## 2. Codebase Stats

- **Entry Point**: `mealie/app.py`
- **Routes**: Distributed in `mealie/routes/`. Sub-routers for `auth`, `recipe`, `household`, `groups`, etc.
- **Data Models**: `mealie/db/models/` contains SQLAlchemy models.
- **Schemas**: `mealie/schema/` contains Pydantic models. These define the API contract.
- **Tests**: Extensive `pytest` suite (`unit_tests`, `integration_tests`). Uses `TestClient` which is in-process.

## 3. Technology Mapping

| Feature | Python (Current) | C# .NET 10 (Target) | Notes |
| :--- | :--- | :--- | :--- |
| **Framework** | FastAPI | ASP.NET Core Web API | Very similar concepts (Controllers, DI). |
| **ORM** | SQLAlchemy | Entity Framework Core (EF Core) | different change tracking, migration styles. |
| **Validation** | Pydantic | DataAnnotations / FluentValidation | Pydantic is very strict/feature-rich. FluentValidation is recommended for parity. |
| **Serialization** | Pydantic / standard json | System.Text.Json | **Critical**: Case conversion (snake_case DB -> camelCase JSON). |
| **Auth** | OAuth2PasswordBearer, JWT | JwtBearer Authentication | Need to share signing key/algo (HS256/RS256). |
| **Dependency Injection** | `Depends(...)` | Native builtin DI | C# DI is scoped/transient/singleton. Match lifetimes carefully. |
| **Background Tasks** | `asyncio` / custom scheduler | `IHostedService` / Quartz.net / Hangfire | Native `BackgroundService` is sufficient for simple tasks. |

## 4. Problematic Areas Identified

### A. Database & Migrations

- **Challenge**: The Python app owns the Alembic migrations.
- **Risk**: If C# tries to manage the schema via EF Core Migrations while Python is still live, conflicts will occur.
- **Mitigation**: Treat the DB as "Database First" for the C# app initially. Scaffold types from existing DB. Do not run EF Migrations until Python is fully decommissioned.

### B. Authentication compatibility

- **Challenge**: C# must accept the *exact same* JWT tokens issued by Python (if users are logged in) or issue compatible ones.
- **Detail**: Check `mealie/core/security.py` for token generation logic.

### C. Slug Generation

- **Challenge**: Mealie uses slugs for recipes. Python's `slugify` might handle unicode/special chars differently from standard C# methods.
- **Impact**: Breaking existing URLs.
- **Mitigation**: Implement a C# slugifier that mimics the Python library exactly (or uses a compatible library).

### D. API Response Shape

- **Challenge**: FastAPI handles validation errors (422 Unprocessable Entity) with a specific JSON body. ASP.NET Core defaults to 400 Bad Request with `ProblemDetails`.
- **Mitigation**: Configure ASP.NET Core `ApiBehaviorOptions` to output the exact same 422 error format. Frontend likely depends on the specific field names in error array.

## 5. Testing Strategy

The existing tests are tightly coupled to the Python runtime (`TestClient(app)`). They cannot be run directly against the C# app without modification.

- **Plan**: Create a "Black Box" test suite (Python script using `httpx`) that hits a Configurable Base URL.
- **Benefit**: Can run against `http://localhost:9000` (Python) AND `http://localhost:5000` (C#) to verify parity.
