# Migration Plan Options

> **Document Version:** 1.0  
> **Last Updated:** January 15, 2026  
> **Status:** Options Defined - Awaiting Selection

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Option 1: Big Bang Migration](#option-1-big-bang-migration)
3. [Option 2: Strangler Fig Pattern](#option-2-strangler-fig-pattern)
4. [Option 3: Parallel Development with API Proxy](#option-3-parallel-development-with-api-proxy)
5. [Comparison Matrix](#comparison-matrix)
6. [Recommendation](#recommendation)

---

## Executive Summary

Three migration strategies are proposed for migrating Mealie from Python/FastAPI to C#/.NET 10. Each has different risk profiles, resource requirements, and timelines.

### Quick Comparison

| Aspect              | Big Bang      | Strangler Fig | API Proxy    |
|--------------------|---------------|---------------|--------------|
| Risk Level         | High          | Low           | Medium       |
| Duration           | 3-4 months    | 6-9 months    | 4-6 months   |
| Parallel Running   | No            | Yes           | Yes          |
| Rollback Ability   | Hard          | Easy          | Moderate     |
| Infrastructure     | Simple        | Complex       | Moderate     |
| Team Size Needed   | 2-3 devs      | 1-2 devs      | 2-3 devs     |

---

## Option 1: Big Bang Migration

### Description

Complete rewrite of the backend in C# before any deployment. The Python backend runs until the C# version is fully ready, then a full cutover occurs.

### Approach

```
Phase 1: Foundation (2 weeks)
├── Set up .NET solution structure
├── Configure EF Core with existing database schema
├── Create domain entities matching SQLAlchemy models
└── Set up authentication (JWT/OIDC/LDAP)

Phase 2: Core Features (4-6 weeks)
├── Migrate Repository layer
├── Migrate Service layer
├── Migrate Controllers (all routes)
└── Implement all DTOs

Phase 3: Advanced Features (3-4 weeks)
├── Recipe scraper (custom implementation)
├── Ingredient parser (simplified or ML-based)
├── Scheduler and background jobs
└── Event bus and notifications

Phase 4: Testing & Polish (2-3 weeks)
├── Full integration testing
├── Performance testing
├── Bug fixes
└── Documentation

Phase 5: Deployment (1 week)
├── Database migration scripts
├── Docker configuration
├── Production deployment
└── Monitoring setup
```

### Pros

- ✅ **Clean slate:** No legacy code intermingling
- ✅ **Simpler architecture:** No need for inter-service communication
- ✅ **Faster final result:** Once done, fully optimized
- ✅ **Easier to optimize:** Can redesign problem areas
- ✅ **Clear milestones:** Progress is measurable

### Cons

- ❌ **High risk:** All-or-nothing deployment
- ❌ **Long development without visible progress:** Users see nothing until done
- ❌ **Feature freeze required:** Can't easily add features during migration
- ❌ **Regression risk:** Must test everything comprehensively
- ❌ **Team knowledge gaps:** May discover issues late

### Risk Mitigation

- Comprehensive test suite before starting
- Frequent API comparison testing
- Feature freeze during migration
- Staged rollout (beta users first)

---

## Option 2: Strangler Fig Pattern

### Description

Gradually replace Python endpoints with C# equivalents. Both systems run simultaneously, with a router directing traffic to the appropriate backend based on migration progress.

### Approach

```
Stage 1: Infrastructure (2 weeks)
├── Set up C# solution alongside Python
├── Configure shared database access
├── Set up API gateway/router (YARP or nginx)
└── Create authentication sharing mechanism

Stage 2: Migrate by Domain (ongoing, ~1 month per domain)
├── Domain 1: Users & Auth
│   ├── Implement C# controllers
│   ├── Test in parallel
│   └── Switch traffic
├── Domain 2: Groups & Households
├── Domain 3: Categories, Tags, Tools
├── Domain 4: Recipes (largest)
├── Domain 5: Meal Plans & Shopping Lists
├── Domain 6: Admin & Reports
└── Domain 7: Scrapers & Parsers

Stage 3: Cleanup (2 weeks)
├── Remove Python code
├── Remove router complexity
├── Consolidate infrastructure
└── Final testing
```

### Architecture During Migration

```
                    ┌─────────────────┐
                    │   API Gateway   │
                    │  (YARP/nginx)   │
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
              ▼                              ▼
    ┌─────────────────┐           ┌─────────────────┐
    │  Python/FastAPI │           │   C# / .NET 10  │
    │   (legacy)      │           │    (new)        │
    └────────┬────────┘           └────────┬────────┘
              │                              │
              └──────────────┬───────────────┘
                             ▼
                    ┌─────────────────┐
                    │    Database     │
                    │ (SQLite/PgSQL)  │
                    └─────────────────┘
```

### Pros

- ✅ **Low risk:** Can rollback individual domains
- ✅ **Continuous delivery:** Users see incremental improvements
- ✅ **Feature development continues:** Non-migrated areas can evolve
- ✅ **Learning opportunity:** Team learns patterns before critical domains
- ✅ **Early validation:** Issues caught early in less critical domains

### Cons

- ❌ **Complex infrastructure:** Need router, shared auth, etc.
- ❌ **Longer timeline:** Slower overall completion
- ❌ **Dual maintenance:** Bug fixes may need both codebases
- ❌ **Database coordination:** Schema changes are complex
- ❌ **Session/auth complexity:** Cross-system authentication challenging

### Domain Migration Order (Recommended)

1. **Users & Auth** - Foundation for everything
2. **Organizers** (Tags, Categories, Tools) - Simple CRUD
3. **Groups & Households** - Required for recipes
4. **Recipes** - Core functionality (largest effort)
5. **Meal Plans & Shopping Lists** - Depends on recipes
6. **Admin & Reports** - Lower traffic
7. **Scrapers & Parsers** - Most complex, migrate last

---

## Option 3: Parallel Development with API Proxy

### Description

Build the complete C# backend in parallel, using an API comparison proxy to ensure compatibility. The proxy forwards requests to both backends and compares responses during development.

### Approach

```
Phase 1: Setup (2 weeks)
├── Create C# solution structure
├── Set up comparison proxy (custom middleware)
├── Configure test environment
└── Create response comparison tooling

Phase 2: Shadow Development (8-12 weeks)
├── Develop C# backend completely
├── Run both backends in test environment
├── Compare responses automatically
├── Fix discrepancies as found
└── Build confidence through shadow traffic

Phase 3: Gradual Traffic Shift (2-4 weeks)
├── 10% traffic to C# (canary)
├── 25% traffic to C#
├── 50% traffic to C#
├── 100% traffic to C#
└── Decommission Python backend
```

### Architecture

```
                    ┌─────────────────┐
                    │   Comparison    │
                    │     Proxy       │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         ▼                   │                   ▼
┌─────────────────┐          │         ┌─────────────────┐
│  Python/FastAPI │          │         │   C# / .NET 10  │
│   (primary)     │          │         │   (shadow)      │
└─────────────────┘          │         └─────────────────┘
                             │
                    ┌────────▼────────┐
                    │    Compare &    │
                    │   Log Diffs     │
                    └─────────────────┘
```

### Pros

- ✅ **Medium risk:** Shadow traffic validates before cutover
- ✅ **High confidence:** Extensive comparison testing
- ✅ **Clean C# codebase:** No strangler pattern compromises
- ✅ **Gradual cutover:** Can shift traffic incrementally
- ✅ **Easy rollback:** Python always available as fallback

### Cons

- ❌ **Double compute costs:** Both backends running
- ❌ **Comparison complexity:** Must handle async operations, timestamps
- ❌ **Development effort:** Extra proxy development needed
- ❌ **Not for write operations:** Hard to compare mutations
- ❌ **Delayed validation:** Must complete C# backend before real testing

### Comparison Proxy Features Needed

- Request forwarding to both backends
- Response body comparison (JSON diff)
- Header comparison
- Timing comparison
- Diff logging and alerting
- Percentage routing control

---

## Comparison Matrix

| Criterion                    | Big Bang | Strangler Fig | API Proxy |
|-----------------------------|----------|---------------|-----------|
| **Risk Level**              | ⭐⭐⭐    | ⭐             | ⭐⭐        |
| **Time to First Value**     | ⭐        | ⭐⭐⭐          | ⭐⭐        |
| **Total Duration**          | ⭐⭐⭐    | ⭐             | ⭐⭐        |
| **Infrastructure Complexity**| ⭐⭐⭐    | ⭐             | ⭐⭐        |
| **Code Quality**            | ⭐⭐⭐    | ⭐⭐           | ⭐⭐⭐      |
| **Rollback Ability**        | ⭐        | ⭐⭐⭐          | ⭐⭐⭐      |
| **Feature Dev During Mig.** | ⭐        | ⭐⭐⭐          | ⭐         |
| **Team Learning Curve**     | ⭐⭐      | ⭐⭐⭐          | ⭐⭐        |
| **Testing Confidence**      | ⭐⭐      | ⭐⭐           | ⭐⭐⭐      |
| **Resource Requirements**   | ⭐⭐      | ⭐⭐⭐          | ⭐         |

*(More stars = better)*

---

## Recommendation

### For Small Teams (1-2 developers): **Option 2 - Strangler Fig**

- Lower risk allows safe iteration
- Can continue feature development
- Learning while migrating

### For Medium Teams (3-4 developers): **Option 3 - API Proxy**

- Best balance of speed and safety
- High testing confidence
- Clean final architecture

### For Tight Deadlines: **Option 1 - Big Bang**

- Fastest total timeline
- Simple architecture
- Requires comprehensive testing upfront

### **Overall Recommendation: Option 2 (Strangler Fig)**

Given that Mealie is a self-hosted application with an active user base, the Strangler Fig pattern offers:

1. Lowest risk to users
2. Ability to ship improvements incrementally
3. Natural validation of the new architecture
4. Flexibility to adjust approach based on learnings

---

## Pros and Cons of Moving to C# (.NET 10)

### Advantages of C# / .NET 10

| Advantage | Description |
|-----------|-------------|
| **Performance** | .NET 10 offers significant performance improvements; often 2-5x faster than Python for CPU-bound operations |
| **Type Safety** | Compile-time type checking catches errors before runtime |
| **Enterprise Support** | Microsoft backing, LTS releases, enterprise-grade tooling |
| **Memory Efficiency** | Better memory management than Python; lower memory footprint |
| **Native AOT** | .NET 10 supports Ahead-of-Time compilation for fast startup |
| **Ecosystem** | Rich package ecosystem via NuGet |
| **Tooling** | Excellent IDE support (VS, Rider, VS Code) |
| **Docker** | Smaller container images with AOT |
| **Async/Await** | First-class async support, similar to FastAPI |
| **Long-term Maintenance** | Strongly typed code is easier to refactor |

### Disadvantages of C# / .NET 10

| Disadvantage | Description |
|--------------|-------------|
| **Recipe Scraper** | No equivalent to `recipe-scrapers` library; requires custom implementation |
| **NLP Parser** | No direct equivalent to `ingredient-parser-nlp`; requires ML.NET or external service |
| **Boilerplate** | C# typically requires more code than Python |
| **Learning Curve** | Team needs C# expertise |
| **Build Time** | Compilation step adds development friction |
| **Community Recipes** | Python has more recipe-related open-source tools |
| **Migration Effort** | Significant time investment required |
| **Testing Rewrite** | All tests must be rewritten |

### Performance Comparison (Estimated)

| Metric | Python/FastAPI | C#/.NET 10 | Improvement |
|--------|---------------|------------|-------------|
| Requests/sec (simple) | ~3,000 | ~15,000 | 5x |
| Memory usage | ~150MB | ~50MB | 3x less |
| Startup time | ~2s | ~0.5s (AOT) | 4x faster |
| Docker image | ~500MB | ~100MB (AOT) | 5x smaller |

---

## Next Steps

1. **Review and select** migration option
2. **Read** [migration-problematic-areas.md](migration-problematic-areas.md)
3. **Review** [migration-testing-strategy.md](migration-testing-strategy.md)
4. **Begin** Phase 1 of selected option
