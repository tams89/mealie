# Problematic Areas for Migration

> **Document Version:** 1.0  
> **Last Updated:** January 15, 2026  
> **Status:** Analysis Complete

## Table of Contents

1. [Critical Challenges](#critical-challenges)
2. [High-Effort Areas](#high-effort-areas)
3. [Medium-Effort Areas](#medium-effort-areas)
4. [Low-Effort Areas](#low-effort-areas)
5. [Mitigation Strategies](#mitigation-strategies)

---

## Critical Challenges

### 1. Recipe Scraper (`recipe-scrapers` library)

**Location:** `mealie/services/scraper/`

**Problem:** The `recipe-scrapers` Python library supports 400+ recipe websites with specific parsing rules for each. No equivalent C# library exists.

**Current Implementation:**

```python
# Uses recipe-scrapers library for structured data extraction
from recipe_scrapers import scrape_me
scraped_data = scrape_me(url)
```

**Impact:** HIGH - Core feature for importing recipes from URLs

**C# Solutions:**

| Solution | Effort | Quality | Maintenance |
|----------|--------|---------|-------------|
| **A. Port recipe-scrapers** | VERY HIGH | HIGH | HIGH |
| **B. Use extruct + custom parsing** | HIGH | MEDIUM | MEDIUM |
| **C. External microservice** | MEDIUM | HIGH | LOW |
| **D. Schema.org only** | LOW | LOW | LOW |

**Recommended:** Option C - Keep Python microservice for scraping only, or Option B with gradual site-specific parser development.

---

### 2. Ingredient Parser (NLP-based)

**Location:** `mealie/services/parser_services/`

**Problem:** Uses `ingredient-parser-nlp` which is a Python ML/NLP library trained on recipe data. No C# equivalent exists.

**Current Parsers:**

1. **BruteForceParser** - Regex-based, portable to C#
2. **NLPParser** - ML-based, uses `ingredient-parser` library ❌
3. **OpenAIParser** - API-based, easily portable ✅

**Impact:** MEDIUM-HIGH - Affects recipe import quality

**C# Solutions:**

| Solution | Effort | Quality | Pros/Cons |
|----------|--------|---------|-----------|
| **A. ML.NET custom model** | VERY HIGH | HIGH | Train new model; long-term better |
| **B. ONNX model export** | HIGH | HIGH | Export Python model to ONNX |
| **C. OpenAI-only parser** | LOW | MEDIUM | External dependency; API costs |
| **D. Enhanced brute-force** | MEDIUM | MEDIUM | No ML; lower accuracy |
| **E. External microservice** | MEDIUM | HIGH | Keep Python parser as service |

**Recommended:** Option C (OpenAI) + Option D (enhanced brute-force) as fallback, or Option E for accuracy.

---

### 3. Multi-Tenancy Repository Pattern

**Location:** `mealie/repos/repository_factory.py`

**Problem:** Complex repository factory with automatic group/household filtering using Python's dynamic features.

**Current Pattern:**

```python
class AllRepositories:
    def __init__(self, session, *, group_id, household_id):
        self.session = session
        self.group_id = group_id
        self.household_id = household_id
    
    @cached_property
    def recipes(self):
        return RepositoryRecipes(..., group_id=self.group_id, ...)
```

**C# Considerations:**

- Need to replicate lazy-loaded repository pattern
- Must maintain automatic tenant filtering
- EF Core query filters can help

**C# Solution:**

```csharp
public class RepositoryFactory : IRepositoryFactory
{
    private readonly AppDbContext _context;
    private readonly ITenantContext _tenant;
    
    private IRecipeRepository? _recipes;
    public IRecipeRepository Recipes => 
        _recipes ??= new RecipeRepository(_context, _tenant);
}
```

**Impact:** MEDIUM - Pattern is achievable but requires careful design

---

## High-Effort Areas

### 4. SQLAlchemy → Entity Framework Core

**Location:** `mealie/db/models/`

**Challenges:**

| Challenge | SQLAlchemy | EF Core | Solution |
|-----------|------------|---------|----------|
| Association proxies | `association_proxy` | Not native | Custom navigation properties |
| Ordering lists | `ordering_list()` | Not native | Custom list wrapper |
| Polymorphic models | `__mapper_args__` | TPH/TPT/TPC | Configure inheritance |
| GUID handling | Custom `GUID` type | Built-in | Use `Guid` type |
| Lazy loading | Default on | Default off | Configure explicitly |

**Recipe Model Specific Issues:**

```python
# Current SQLAlchemy
household_id: AssociationProxy[GUID] = association_proxy("user", "household_id")
```

This association proxy pattern doesn't exist in EF Core and requires:

- Computed property with navigation
- Or denormalized column

**Migration Steps:**

1. Create EF Core entities matching schema
2. Use Fluent API for complex configurations
3. Test all relationships thoroughly
4. Create data migration scripts

---

### 5. Authentication System

**Location:** `mealie/routes/auth/`, `mealie/core/security.py`

**Components:**

| Component | Python Library | C# Equivalent | Effort |
|-----------|---------------|---------------|--------|
| JWT Auth | `pyjwt` | `Microsoft.IdentityModel.Tokens` | LOW |
| OIDC | `authlib` | `Microsoft.AspNetCore.Authentication.OpenIdConnect` | MEDIUM |
| LDAP | `python-ldap` | `Novell.Directory.Ldap.NETStandard` | MEDIUM |
| Sessions | `starlette.sessions` | `Microsoft.AspNetCore.Session` | LOW |
| Password Hash | `bcrypt` | `BCrypt.Net-Next` | LOW |

**Challenges:**

- Token format must be backward compatible
- Existing tokens should work after migration
- OIDC state management

---

### 6. Background Job Scheduler

**Location:** `mealie/services/scheduler/`

**Current Implementation:**

- Custom scheduler using Python threading
- Periodic tasks for cleanup, backups, etc.

**C# Options:**

1. **Hangfire** - Full-featured, persistent jobs
2. **Quartz.NET** - Enterprise scheduler
3. **Built-in `BackgroundService`** - Simple, no persistence

**Recommended:** Hangfire for persistent, distributed jobs

---

## Medium-Effort Areas

### 7. Email Service

**Location:** `mealie/services/email/`

**Python:** Custom SMTP via `smtplib`  
**C#:** `MailKit` or `FluentEmail`

**Effort:** LOW-MEDIUM - Straightforward replacement

---

### 8. Image Processing

**Location:** `mealie/services/recipe/recipe_data_service.py`

**Python:** `Pillow`, `pillow-heif`  
**C#:** `ImageSharp` (preferred) or `SkiaSharp`

**Considerations:**

- HEIF support may need additional library
- Image optimization settings must match
- Path handling differences (Linux vs Windows)

---

### 9. OpenAI Integration

**Location:** `mealie/services/openai/`

**Python:** `openai` SDK  
**C#:** `Azure.AI.OpenAI` or `OpenAI-API-dotnet`

**Effort:** LOW - API-based, straightforward

---

### 10. Notification Service (Apprise)

**Location:** `mealie/services/event_bus_service/`

**Python:** `apprise` (supports 80+ notification services)  
**C#:** No equivalent - requires custom implementation

**Solution Options:**

1. Keep apprise as Python microservice
2. Implement subset of notifications manually
3. Use cloud notification services (Azure Notification Hub)

---

## Low-Effort Areas

### 11. Configuration System

**Python:** `pydantic-settings` with env vars  
**C#:** `IConfiguration` with `appsettings.json` + env vars

**Effort:** LOW - Well-supported in .NET

---

### 12. Logging

**Python:** Python `logging` module  
**C#:** `Serilog` or `Microsoft.Extensions.Logging`

**Effort:** LOW - Standard patterns

---

### 13. API Documentation

**Python:** FastAPI auto-generates OpenAPI  
**C#:** Swashbuckle or NSwag

**Effort:** LOW - Well-supported in ASP.NET Core

---

## Mitigation Strategies

### Strategy 1: Microservice Extraction

Keep problematic Python components as microservices:

```
┌─────────────────────────────────────────────────────────┐
│                 C# Backend (.NET 10)                    │
│                 (Main Application)                       │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP/gRPC
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│   Recipe    │ │ Ingredient  │ │   Apprise   │
│  Scraper    │ │   Parser    │ │   Notifier  │
│  (Python)   │ │  (Python)   │ │  (Python)   │
└─────────────┘ └─────────────┘ └─────────────┘
```

**Pros:** Minimal risk for complex features  
**Cons:** Infrastructure complexity, multiple containers

---

### Strategy 2: Gradual Feature Parity

Start with basic implementations, enhance over time:

| Feature | Phase 1 | Phase 2 | Phase 3 |
|---------|---------|---------|---------|
| Scraper | Schema.org only | Top 20 sites | Full coverage |
| Parser | Brute force + OpenAI | Enhanced regex | ML model |
| Notify | Email only | Webhooks | Full apprise |

---

### Strategy 3: External Service Integration

Replace with cloud/external services:

| Component | External Option |
|-----------|-----------------|
| Recipe Scraper | Custom Lambda/Function |
| Ingredient Parser | Azure Cognitive Services |
| Notifications | SendGrid, Twilio, etc. |

---

## Risk Assessment Summary

| Area | Risk | Impact | Mitigation |
|------|------|--------|------------|
| Recipe Scraper | HIGH | HIGH | Microservice or gradual port |
| Ingredient Parser | HIGH | MEDIUM | OpenAI fallback |
| Multi-tenancy | MEDIUM | HIGH | Careful EF Core design |
| SQLAlchemy → EF | MEDIUM | HIGH | Thorough testing |
| Auth System | MEDIUM | HIGH | Token compatibility |
| Scheduler | LOW | MEDIUM | Use Hangfire |
| Other Services | LOW | LOW | Standard replacements |

---

## Recommended Priority Order

1. **Phase 1:** Foundation (entities, repos, auth) - avoid scraper/parser
2. **Phase 2:** Core CRUD (recipes, users, groups) - no ML features
3. **Phase 3:** Scraper/parser - as microservices or simplified
4. **Phase 4:** Full feature parity - enhance scraper/parser

---

## Related Documents

- [00-project-overview.md](00-project-overview.md)
- [01-migration-plan.md](01-migration-plan.md)
- [03-testing-strategy.md](03-testing-strategy.md)
