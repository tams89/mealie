# Mealie Python to C# (.NET 10) Migration - Copilot Instructions

## Project Overview

This document provides instructions for AI assistants (GitHub Copilot, etc.) working on the migration of Mealie from Python (FastAPI) to C# (.NET 10).

**Original Stack:**

- **Backend:** Python 3.12, FastAPI, SQLAlchemy ORM, Pydantic
- **Database:** SQLite/PostgreSQL via SQLAlchemy
- **Frontend:** Nuxt 3 (Vue 3 + TypeScript) - *remains unchanged*
- **Auth:** JWT, LDAP, OIDC

**Target Stack:**

- **Backend:** C# 13, .NET 10, ASP.NET Core Minimal APIs or Controllers
- **ORM:** Entity Framework Core 10
- **Database:** SQLite/PostgreSQL (unchanged)
- **API Documentation:** OpenAPI/Swagger (Swashbuckle or NSwag)
- **Validation:** FluentValidation or DataAnnotations
- **Frontend:** Nuxt 3 (Vue 3 + TypeScript) - *remains unchanged*

## Architecture Mapping (Python → C#)

### Pattern Equivalences

| Python (FastAPI)           | C# (.NET 10)                          |
|---------------------------|---------------------------------------|
| FastAPI App               | ASP.NET Core WebApplication           |
| Pydantic Models           | Records/Classes with DataAnnotations  |
| SQLAlchemy ORM            | Entity Framework Core                 |
| Alembic Migrations        | EF Core Migrations                    |
| Dependency Injection      | Built-in DI Container                 |
| Repository Pattern        | Repository Pattern (same concept)     |
| Service Layer             | Service Layer (same concept)          |
| Controllers               | API Controllers or Minimal APIs       |
| pytest                    | xUnit/NUnit/MSTest                    |
| uvicorn                   | Kestrel                               |

### Directory Structure Mapping

```
Python (mealie/)              →    C# (src/)
├── routes/                   →    ├── Api/Controllers/
├── services/                 →    ├── Application/Services/
├── repos/                    →    ├── Infrastructure/Repositories/
├── db/models/                →    ├── Domain/Entities/
├── schema/                   →    ├── Application/DTOs/
├── core/                     →    ├── Infrastructure/
└── alembic/                  →    └── Infrastructure/Migrations/
```

## Coding Standards for C# Migration

### General Guidelines

1. **Use latest C# features:** Primary constructors, collection expressions, required properties, file-scoped namespaces
2. **Nullable reference types:** Enable and handle properly
3. **Records for DTOs:** Use records for immutable DTOs
4. **Async/await everywhere:** All I/O operations should be async
5. **Repository pattern:** Maintain existing pattern with `IRepository<T>` interfaces
6. **Unit of Work:** Use `DbContext` as Unit of Work

### Naming Conventions

| Concept          | C# Convention                    | Example                      |
|-----------------|----------------------------------|------------------------------|
| Class           | PascalCase                       | `RecipeService`              |
| Interface       | IPascalCase                      | `IRecipeRepository`          |
| Method          | PascalCase                       | `GetRecipeById`              |
| Property        | PascalCase                       | `RecipeName`                 |
| Private field   | _camelCase                       | `_recipeRepository`          |
| Parameter       | camelCase                        | `recipeId`                   |
| Async method    | PascalCaseAsync                  | `GetRecipeByIdAsync`         |

### Entity Framework Configuration

```csharp
// Entity configuration using Fluent API (preferred)
public class RecipeConfiguration : IEntityTypeConfiguration<Recipe>
{
    public void Configure(EntityTypeBuilder<Recipe> builder)
    {
        builder.HasKey(r => r.Id);
        builder.HasIndex(r => new { r.Slug, r.GroupId }).IsUnique();
        builder.HasMany(r => r.Ingredients).WithOne().OnDelete(DeleteBehavior.Cascade);
    }
}
```

### DTOs and Validation

```csharp
// Use records for DTOs
public record RecipeCreateDto(
    [Required] string Name,
    string? Description,
    List<IngredientDto> Ingredients
);

// Or FluentValidation
public class RecipeCreateDtoValidator : AbstractValidator<RecipeCreateDto>
{
    public RecipeCreateDtoValidator()
    {
        RuleFor(x => x.Name).NotEmpty().MaximumLength(200);
    }
}
```

### Multi-tenancy Pattern

The existing group/household multi-tenancy must be preserved:

```csharp
public interface ITenantContext
{
    Guid? GroupId { get; }
    Guid? HouseholdId { get; }
}

public class TenantRepository<T> : IRepository<T> where T : class, ITenantEntity
{
    // Filter queries by GroupId/HouseholdId automatically
}
```

## Migration Phases Reference

See [migration-plan.md](../docs/migration/migration-plan.md) for detailed phases.

## Testing Requirements

- **Unit Tests:** Use xUnit with Moq/NSubstitute
- **Integration Tests:** Use WebApplicationFactory
- **Test Naming:** `MethodName_StateUnderTest_ExpectedBehavior`
- **Arrange-Act-Assert:** Follow AAA pattern

```csharp
[Fact]
public async Task GetRecipeById_ValidId_ReturnsRecipe()
{
    // Arrange
    var recipeId = Guid.NewGuid();
    var expectedRecipe = new Recipe { Id = recipeId, Name = "Test" };
    _mockRepo.Setup(r => r.GetByIdAsync(recipeId)).ReturnsAsync(expectedRecipe);

    // Act
    var result = await _service.GetRecipeByIdAsync(recipeId);

    // Assert
    Assert.NotNull(result);
    Assert.Equal(expectedRecipe.Name, result.Name);
}
```

## API Compatibility

The REST API must maintain backward compatibility with the existing frontend:

1. **Same endpoints:** `/api/recipes`, `/api/users`, etc.
2. **Same request/response shapes:** JSON structure must match
3. **Same authentication:** JWT tokens must be compatible
4. **OpenAPI spec:** Generate matching OpenAPI specification

## Key Dependencies to Research

| Python Package        | C# Equivalent                     |
|-----------------------|-----------------------------------|
| `fastapi`             | ASP.NET Core                      |
| `pydantic`            | DataAnnotations / FluentValidation|
| `sqlalchemy`          | Entity Framework Core             |
| `alembic`             | EF Core Migrations                |
| `bcrypt`              | BCrypt.Net-Next                   |
| `pyjwt`               | System.IdentityModel.Tokens.Jwt   |
| `python-ldap`         | Novell.Directory.Ldap.NETStandard |
| `authlib`             | OpenIddict / IdentityServer       |
| `recipe-scrapers`     | Custom implementation needed      |
| `ingredient-parser-nlp` | Custom implementation needed    |
| `pillow`              | ImageSharp or SkiaSharp           |
| `httpx`               | HttpClient                        |
| `apprise`             | Custom notification service       |
| `openai`              | Azure.AI.OpenAI or OpenAI-API     |
| `rapidfuzz`           | FuzzySharp                        |

## Commands Reference

```bash
# Create new solution
dotnet new sln -n Mealie

# Create projects
dotnet new webapi -n Mealie.Api
dotnet new classlib -n Mealie.Domain
dotnet new classlib -n Mealie.Application
dotnet new classlib -n Mealie.Infrastructure
dotnet new xunit -n Mealie.Tests.Unit
dotnet new xunit -n Mealie.Tests.Integration

# Add to solution
dotnet sln add src/Mealie.Api
dotnet sln add src/Mealie.Domain
# etc.

# Run tests
dotnet test

# Run application
dotnet run --project src/Mealie.Api

# EF Core migrations
dotnet ef migrations add InitialCreate -p src/Mealie.Infrastructure -s src/Mealie.Api
dotnet ef database update -p src/Mealie.Infrastructure -s src/Mealie.Api
```

## Important Notes

1. **Frontend compatibility:** The Nuxt 3 frontend must work unchanged with the new C# backend
2. **Database compatibility:** Existing databases should be migratable
3. **API versioning:** Consider adding API versioning for future changes
4. **Docker:** Update Dockerfile for .NET runtime
5. **Configuration:** Use `appsettings.json` + environment variables (same as current approach)

## Files to Update After Each Migration Step

After completing each migration phase:

1. Update [migration-progress.md](../docs/migration/migration-progress.md)
2. Run all tests (both Python and C# during transition)
3. Update this instruction file if patterns change
