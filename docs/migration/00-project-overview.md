# Mealie Migration Analysis - Project Overview

> **Document Version:** 1.0  
> **Last Updated:** January 15, 2026  
> **Status:** Initial Analysis Complete

## Table of Contents

1. [Current Architecture](#current-architecture)
2. [Codebase Statistics](#codebase-statistics)
3. [Key Components](#key-components)
4. [Dependencies Analysis](#dependencies-analysis)
5. [Related Documents](#related-documents)

---

## Current Architecture

### Technology Stack

| Layer          | Technology                    | Version     |
|---------------|-------------------------------|-------------|
| Backend       | Python + FastAPI              | 3.12 / 0.128|
| ORM           | SQLAlchemy                    | 2.0.45      |
| Validation    | Pydantic                      | 2.12.5      |
| Database      | SQLite / PostgreSQL           | -           |
| Migrations    | Alembic                       | 1.18.0      |
| Frontend      | Nuxt 3 (Vue 3 + TypeScript)   | 3.x         |
| Server        | Uvicorn                       | 0.40.0      |

### Architecture Pattern

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (Nuxt 3)                       │
│                   (Not changing in migration)               │
└─────────────────────────┬───────────────────────────────────┘
                          │ REST API (JSON)
┌─────────────────────────▼───────────────────────────────────┐
│                    Routes/Controllers                        │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ BasePublicController │ BaseUserController │ BaseAdmin... ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                     Services Layer                           │
│  Business logic, orchestration, external integrations        │
│  (scraper, parser, email, scheduler, etc.)                   │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                   Repository Layer                           │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ AllRepositories (Factory) → GroupRepo, HouseholdRepo... ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                  SQLAlchemy ORM Layer                        │
│                   Models/Entities                            │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                 Database (SQLite/PostgreSQL)                 │
└─────────────────────────────────────────────────────────────┘
```

### Multi-Tenancy Model

```
Group (Organization)
  └── Household (Family/Unit)
        ├── Recipes
        ├── Meal Plans
        ├── Shopping Lists
        └── Users (belong to both Group and Household)
```

---

## Codebase Statistics

### Backend (mealie/)

| Component           | Files | Purpose                              |
|--------------------|-------|--------------------------------------|
| `routes/`          | ~50   | API Controllers                      |
| `services/`        | ~40   | Business Logic                       |
| `repos/`           | ~15   | Data Access                          |
| `db/models/`       | ~30   | SQLAlchemy Entities                  |
| `schema/`          | ~60   | Pydantic DTOs                        |
| `core/`            | ~20   | Configuration, Security, Utilities   |
| `alembic/`         | ~15   | Database Migrations                  |

### Route Domains

| Domain            | Path                    | Description                   |
|-------------------|-------------------------|-------------------------------|
| Auth              | `/routes/auth/`         | Login, OIDC, LDAP             |
| Recipe            | `/routes/recipe/`       | CRUD for recipes              |
| Groups            | `/routes/groups/`       | Group management              |
| Households        | `/routes/households/`   | Household management          |
| Users             | `/routes/users/`        | User management               |
| Admin             | `/routes/admin/`        | Admin-only operations         |
| Media             | `/routes/media/`        | Image/file handling           |
| Organizers        | `/routes/organizers/`   | Tags, Categories, Tools       |
| Parser            | `/routes/parser/`       | Ingredient parsing            |
| Explore           | `/routes/explore/`      | Public recipe exploration     |

### Service Domains

| Service                | Purpose                                      |
|-----------------------|----------------------------------------------|
| `recipe/`             | Recipe CRUD, bulk operations                 |
| `scraper/`            | Web scraping for recipes                     |
| `parser_services/`    | NLP ingredient parsing                       |
| `email/`              | SMTP email notifications                     |
| `scheduler/`          | Background job scheduling                    |
| `backups_v2/`         | Backup/restore functionality                 |
| `openai/`             | AI recipe generation                         |
| `event_bus_service/`  | Event publishing/webhooks                    |
| `user_services/`      | User registration, password reset            |
| `group_services/`     | Group-level operations                       |
| `household_services/` | Household-level operations                   |

---

## Key Components

### 1. Recipe Model (Core Entity)

- **Location:** `mealie/db/models/recipe/recipe.py`
- **Relationships:** Categories, Tags, Tools, Ingredients, Instructions, Comments, Timeline
- **Complexity:** High - many-to-many relationships, association proxies

### 2. Repository Factory

- **Location:** `mealie/repos/repository_factory.py`
- **Purpose:** Central factory for all repositories
- **Pattern:** Lazy-loaded cached properties
- **Multi-tenancy:** Automatic group/household filtering

### 3. Base Controllers

- **Location:** `mealie/routes/_base/base_controllers.py`
- **Hierarchy:**
  - `_BaseController` - Session, repos, settings
  - `BasePublicController` - Public endpoints
  - `BaseUserController` - Authenticated endpoints
  - `BaseAdminController` - Admin-only endpoints
  - `BaseCrudController` - CRUD with event publishing

### 4. Authentication

- **JWT:** PyJWT for token generation/validation
- **OIDC:** AuthLib for OpenID Connect
- **LDAP:** python-ldap for directory auth
- **Sessions:** Starlette SessionMiddleware

### 5. Recipe Scraper

- **Location:** `mealie/services/scraper/`
- **Dependency:** `recipe-scrapers` library (Python-specific)
- **Complexity:** High - custom scraping strategies

### 6. Ingredient Parser

- **Location:** `mealie/services/parser_services/`
- **Dependency:** `ingredient-parser-nlp` (Python NLP library)
- **Complexity:** Very High - NLP-based parsing

---

## Dependencies Analysis

### Critical Dependencies (Hard to Replace)

| Package                | Purpose              | C# Alternative          | Effort |
|-----------------------|----------------------|-------------------------|--------|
| `recipe-scrapers`     | Recipe web scraping  | Custom implementation   | HIGH   |
| `ingredient-parser-nlp`| NLP ingredient parse | Custom ML model needed  | VERY HIGH |
| `extruct`             | Structured data extraction | AngleSharp + custom | MEDIUM |

### Standard Dependencies (Easy to Replace)

| Package      | Purpose           | C# Alternative                    | Effort |
|-------------|-------------------|-----------------------------------|--------|
| `fastapi`   | Web framework     | ASP.NET Core                      | MEDIUM |
| `sqlalchemy`| ORM               | Entity Framework Core             | MEDIUM |
| `pydantic`  | Validation        | FluentValidation / DataAnnotations| LOW    |
| `bcrypt`    | Password hashing  | BCrypt.Net-Next                   | LOW    |
| `pyjwt`     | JWT tokens        | System.IdentityModel.Tokens.Jwt   | LOW    |
| `Pillow`    | Image processing  | ImageSharp / SkiaSharp            | LOW    |
| `httpx`     | HTTP client       | HttpClient                        | LOW    |
| `PyYAML`    | YAML parsing      | YamlDotNet                        | LOW    |

### Integration Dependencies

| Package       | Purpose              | C# Alternative              | Notes            |
|--------------|----------------------|----------------------------|------------------|
| `authlib`    | OIDC client          | OpenIddict / custom        | MEDIUM effort    |
| `python-ldap`| LDAP auth            | Novell.Directory.Ldap      | LOW effort       |
| `apprise`    | Notifications        | Custom notification service | MEDIUM effort    |
| `openai`     | AI features          | Azure.AI.OpenAI            | LOW effort       |
| `paho-mqtt`  | MQTT messaging       | MQTTnet                    | LOW effort       |

---

## Related Documents

| Document | Purpose |
|----------|---------|
| [migration-plan.md](migration-plan.md) | Detailed migration options and phases |
| [migration-progress.md](migration-progress.md) | Track progress during migration |
| [migration-problematic-areas.md](migration-problematic-areas.md) | Known challenges and solutions |
| [migration-testing-strategy.md](migration-testing-strategy.md) | Testing approach and requirements |
| [../copilot-instructions-csharp-migration.md](../../.github/copilot-instructions-csharp-migration.md) | AI assistant guidelines |

---

## Next Steps

1. ✅ Complete project analysis
2. ⏳ Define migration plan options
3. ⏳ Identify problematic areas
4. ⏳ Create test strategy
5. ⏳ Choose migration approach
6. ⏳ Begin migration
