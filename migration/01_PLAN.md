# Migration Plan

## Executive Summary

Migrating Mealie backend from Python (FastAPI) to C# (.NET 10) is a complex but feasible task. The recommended approach is the **Strangler Fig Pattern** using a Reverse Proxy (YARP) to incrementally replace endpoints. This minimizes risk and allows for continuous delivery of the migration.

## Options Considered

### Option 1: Big Bang Rewrite

Complete the entire C# application offline, then switch over in one release.

- **Pros**: Cleanest C# code (no legacy constraints during dev), no proxy complexity.
- **Cons**: High risk of regression. Delayed feedback. Authentication/State bugs won't be found until the end.
- **Verdict**: Rejected due to high risk and complexity of Mealie.

### Option 2: Strangler Fig (Recommended)

Use **YARP (Yet Another Reverse Proxy)** in the C# application.

- **Mechanism**: The C# app acts as the entry point. It handles routes it has implemented (e.g., `/api/health`) and proxies everything else to the running Python application.
- **Pros**: Zero downtime migration. Can verify Auth and DB access incrementally.
- **Cons**: Overhead of running two services side-by-side during usage.

### Option 3: Vertical Slice (Route-by-Route without Proxy)

Run both apps on different ports, update Frontend to point to C# for specific calls.

- **Pros**: Simpler backend setup.
- **Cons**: Requires complex Frontend changes (managing two API base URLs). High coupling between Frontend and Migration status.
- **Verdict**: Rejected. Frontend should remain agnostic.

---

## Detailed Plan: Strangler Fig with .NET 10

### Phase 1: Foundation & Proxy

1. **Initialize Solution**: Create `Mealie.sln`, `Mealie.Api`, `Mealie.Tests`.
2. **Setup YARP**: Configure `Mealie.Api` to forward all requests `*` to `localhost:9000` (Python).
    - Result: C# App runs on `5000`, User browses `5000`, sees Python app.
3. **Database Scaffolding**: Reverse engineer EF Core models from the existing database schema.
    - *Constraint*: Do not enable EF Migrations yet. Use existing DB schema.

### Phase 2: Authentication Bridge

1. **JWT Compat**: Implement `JwtBearer` auth in C# using the exact same `SECRET_KEY` and signing algorithm as Python.
2. **Verify**: Implement a strictly authenticated endpoint (e.g., `/api/users/me`) in C# and verify a Python-issued token works.

### Phase 3: Domain Migration (Iterative)

Migrate domains in order of dependency/complexity.

1. **System/Utility**: `health`, `about`, `version`.
2. **Users/Groups**: `POST /auth/login`, `GET /users`, `GET /groups`.
3. **Recipes (Read-Only)**: `GET /recipes`, `GET /recipes/{slug}`.
4. **Recipes (Write)**: `POST /recipes`, `PUT /recipes`.
5. **Complex Logic**: Scrapers, Meal Plans, Shopping Lists.

### Phase 4: Finalization

1. **Background Tasks**: Migrate schedulers using `IHostedService`.
2. **Cutover**: Remove YARP. Stop Python container.
3. **EF Migrations**: Enable EF Core Migrations to take ownership of the DB schema.

---

## Technical Considerations

### C# .NET 10: Pros & Cons

**Pros**:

- **Performance**: ASP.NET Core is significantly faster than FastAPI (though FastAPI is fast for Python).
- **Type Safety**: Compile-time checking prevents an entire class of "runtime" bugs common in dynamic languages.
- **Ecosystem**: High-quality libraries for everything (Auth, DB, Validation).
- **Tooling**: Visual Studio / VS Code C# Dev Kit integration is superior for refactoring.

**Cons**:

- **Verbosity**: C# generally requires more boilerplate than Python (though minimized in .NET 10 Minimal APIs).
- **Migration Effort**: Rewrite is non-trivial. Logic is not copy-paste.
- **Flexibility**: Pydantic models in Python handle loose/fuzzy validation gracefully. C# is stricter, which is good for quality but hard for migration.

### Problematic Areas

- **Pydantic Validation Response**: matching the `422 Unprocessable Entity` detailed JSON format is mandatory for Frontend compatibility.
- **Snake_case vs CamelCase**: Python DB is snake_case. C# Properties are PascalCase. JSON is camelCase.
  - *Solution*: Use `[JsonPropertyName("camelCaseName")]` or global `JsonNamingPolicy.CamelCase`.
- **Slugify**: Python's `python-slugify` is robust. C# implementation must be tested against a dataset of existing slugs.

---

## Regression Testing Strategy

Requirement: "Set of unit and integration tests ... for full coverage regression testing".

Since we cannot easily run Python `TestClient` against C#, we will create a **Portable Regression Suite**.

- **Tool**: Python script using `httpx` and `pytest`.
- **Config**: Accepts `--base-url`.
- **Scope**:
    1. **Auth**: Login, Get Token, Refresh.
    2. **Recipe**: CRUD lifecycle.
    3. **Search**: Filtering accuracy.
- **Workflow**:
    1. Run `pytest regression_suite/` against `http://localhost:9000` (Baseline: PASS).
    2. Run `pytest regression_suite/` against `http://localhost:5000` (Target: PASS).
