# Testing Strategy for Migration

> **Document Version:** 1.0  
> **Last Updated:** January 15, 2026  
> **Status:** Strategy Defined

## Table of Contents

1. [Testing Philosophy](#testing-philosophy)
2. [Test Categories](#test-categories)
3. [Pre-Migration Test Requirements](#pre-migration-test-requirements)
4. [Test Coverage by Domain](#test-coverage-by-domain)
5. [API Contract Testing](#api-contract-testing)
6. [C# Test Framework Setup](#c-test-framework-setup)
7. [Regression Testing Process](#regression-testing-process)

---

## Testing Philosophy

### Goals

1. **Ensure API compatibility:** Frontend must work unchanged
2. **Validate business logic:** Same inputs produce same outputs
3. **Database integrity:** Data consistency across migration
4. **Performance baseline:** No regressions in response times

### Testing Pyramid

```
                    ┌─────────────────┐
                    │   E2E Tests     │  ← Cypress/Playwright (existing)
                    │    (few)        │
                    ├─────────────────┤
                    │  Integration    │  ← API tests with real DB
                    │   Tests         │
                    ├─────────────────┤
                    │   Unit Tests    │  ← Service & Repository tests
                    │    (many)       │
                    └─────────────────┘
```

---

## Test Categories

### 1. Unit Tests

- **Purpose:** Test individual components in isolation
- **Mocking:** All dependencies mocked
- **Speed:** Fast (<1ms per test)
- **Coverage:** 80%+ of services and repositories

### 2. Integration Tests

- **Purpose:** Test component interactions with real database
- **Database:** In-memory SQLite or test PostgreSQL
- **Speed:** Moderate (100-500ms per test)
- **Coverage:** All API endpoints

### 3. API Contract Tests

- **Purpose:** Ensure response shapes match exactly
- **Method:** Compare Python and C# responses
- **Tool:** Custom comparison or Pact

### 4. End-to-End Tests

- **Purpose:** Full workflow validation
- **Tool:** Existing Cypress tests (unchanged)

---

## Pre-Migration Test Requirements

Before starting migration, create comprehensive tests for each domain. These tests will serve as the acceptance criteria for the C# implementation.

### Test File Structure

```
tests/
├── pre_migration/                    # NEW: Pre-migration tests
│   ├── api_contracts/               # JSON request/response snapshots
│   │   ├── recipes/
│   │   ├── users/
│   │   ├── groups/
│   │   └── ...
│   ├── unit/
│   │   ├── test_recipe_service.py
│   │   ├── test_user_service.py
│   │   └── ...
│   └── integration/
│       ├── test_recipe_api.py
│       ├── test_user_api.py
│       └── ...
├── integration_tests/               # Existing tests
├── unit_tests/                      # Existing tests
└── ...
```

---

## Test Coverage by Domain

### Domain 1: Authentication & Users

#### Unit Tests Required

| Test | Description | Priority |
|------|-------------|----------|
| `test_password_hashing` | BCrypt hash/verify | HIGH |
| `test_jwt_token_generation` | Create valid JWT | HIGH |
| `test_jwt_token_validation` | Validate JWT, check expiry | HIGH |
| `test_user_creation` | Create user with valid data | HIGH |
| `test_user_update` | Update user fields | MEDIUM |
| `test_ldap_authentication` | LDAP auth flow (mocked) | MEDIUM |
| `test_oidc_authentication` | OIDC flow (mocked) | MEDIUM |

#### Integration Tests Required

| Test | Endpoint | Method | Priority |
|------|----------|--------|----------|
| `test_register_user` | `/api/users/register` | POST | HIGH |
| `test_login` | `/api/auth/token` | POST | HIGH |
| `test_refresh_token` | `/api/auth/refresh` | POST | HIGH |
| `test_get_current_user` | `/api/users/self` | GET | HIGH |
| `test_update_user` | `/api/users/{id}` | PUT | MEDIUM |
| `test_change_password` | `/api/users/password` | PUT | MEDIUM |
| `test_forgot_password` | `/api/users/forgot-password` | POST | MEDIUM |

---

### Domain 2: Groups & Households

#### Unit Tests Required

| Test | Description | Priority |
|------|-------------|----------|
| `test_group_creation` | Create group | HIGH |
| `test_household_creation` | Create household in group | HIGH |
| `test_user_group_assignment` | Assign user to group | HIGH |
| `test_group_preferences` | Get/set preferences | MEDIUM |
| `test_household_preferences` | Get/set preferences | MEDIUM |

#### Integration Tests Required

| Test | Endpoint | Method | Priority |
|------|----------|--------|----------|
| `test_get_group` | `/api/groups/self` | GET | HIGH |
| `test_get_household` | `/api/households/self` | GET | HIGH |
| `test_list_group_members` | `/api/groups/members` | GET | HIGH |
| `test_update_group_preferences` | `/api/groups/preferences` | PUT | MEDIUM |
| `test_create_invite_token` | `/api/households/invitations` | POST | MEDIUM |

---

### Domain 3: Recipes (Core)

#### Unit Tests Required

| Test | Description | Priority |
|------|-------------|----------|
| `test_recipe_creation` | Create recipe with all fields | HIGH |
| `test_recipe_slug_generation` | Generate unique slug | HIGH |
| `test_recipe_validation` | Validate required fields | HIGH |
| `test_ingredient_parsing` | Parse ingredient strings | HIGH |
| `test_recipe_scaling` | Scale ingredient quantities | MEDIUM |
| `test_recipe_export_json` | Export to JSON format | MEDIUM |
| `test_recipe_export_zip` | Export with images | MEDIUM |
| `test_recipe_search` | Full-text search | HIGH |
| `test_recipe_filtering` | Filter by category/tag | HIGH |

#### Integration Tests Required

| Test | Endpoint | Method | Priority |
|------|----------|--------|----------|
| `test_create_recipe` | `/api/recipes` | POST | HIGH |
| `test_get_recipe` | `/api/recipes/{slug}` | GET | HIGH |
| `test_update_recipe` | `/api/recipes/{slug}` | PUT | HIGH |
| `test_delete_recipe` | `/api/recipes/{slug}` | DELETE | HIGH |
| `test_list_recipes` | `/api/recipes` | GET | HIGH |
| `test_search_recipes` | `/api/recipes` | GET (query) | HIGH |
| `test_create_from_url` | `/api/recipes/create-url` | POST | HIGH |
| `test_create_from_html` | `/api/recipes/create-from-html` | POST | MEDIUM |
| `test_recipe_image_upload` | `/api/recipes/{slug}/image` | PUT | MEDIUM |
| `test_recipe_export` | `/api/recipes/{slug}/exports` | GET | MEDIUM |
| `test_recipe_duplicate` | `/api/recipes/{slug}/duplicate` | POST | MEDIUM |

---

### Domain 4: Categories, Tags, Tools (Organizers)

#### Unit Tests Required

| Test | Description | Priority |
|------|-------------|----------|
| `test_category_creation` | Create category | HIGH |
| `test_tag_creation` | Create tag | HIGH |
| `test_tool_creation` | Create tool | HIGH |
| `test_category_slug` | Generate category slug | MEDIUM |
| `test_get_empty_categories` | Find unused categories | LOW |

#### Integration Tests Required

| Test | Endpoint | Method | Priority |
|------|----------|--------|----------|
| `test_list_categories` | `/api/organizers/categories` | GET | HIGH |
| `test_create_category` | `/api/organizers/categories` | POST | HIGH |
| `test_update_category` | `/api/organizers/categories/{id}` | PUT | MEDIUM |
| `test_delete_category` | `/api/organizers/categories/{id}` | DELETE | MEDIUM |
| `test_list_tags` | `/api/organizers/tags` | GET | HIGH |
| `test_list_tools` | `/api/organizers/tools` | GET | HIGH |

---

### Domain 5: Meal Plans

#### Unit Tests Required

| Test | Description | Priority |
|------|-------------|----------|
| `test_meal_plan_creation` | Create meal plan entry | HIGH |
| `test_meal_plan_rules` | Apply random selection rules | MEDIUM |
| `test_meal_plan_date_range` | Get plans for date range | HIGH |

#### Integration Tests Required

| Test | Endpoint | Method | Priority |
|------|----------|--------|----------|
| `test_list_meal_plans` | `/api/households/mealplans` | GET | HIGH |
| `test_create_meal_plan` | `/api/households/mealplans` | POST | HIGH |
| `test_update_meal_plan` | `/api/households/mealplans/{id}` | PUT | MEDIUM |
| `test_delete_meal_plan` | `/api/households/mealplans/{id}` | DELETE | MEDIUM |
| `test_random_meal_plan` | `/api/households/mealplans/random` | POST | MEDIUM |

---

### Domain 6: Shopping Lists

#### Unit Tests Required

| Test | Description | Priority |
|------|-------------|----------|
| `test_shopping_list_creation` | Create list | HIGH |
| `test_add_item` | Add item to list | HIGH |
| `test_check_item` | Mark item as checked | HIGH |
| `test_add_recipe_items` | Add recipe ingredients | HIGH |
| `test_merge_similar_items` | Combine duplicate items | MEDIUM |
| `test_label_assignment` | Assign labels to items | MEDIUM |

#### Integration Tests Required

| Test | Endpoint | Method | Priority |
|------|----------|--------|----------|
| `test_list_shopping_lists` | `/api/households/shopping/lists` | GET | HIGH |
| `test_create_shopping_list` | `/api/households/shopping/lists` | POST | HIGH |
| `test_get_shopping_list` | `/api/households/shopping/lists/{id}` | GET | HIGH |
| `test_add_item_to_list` | `/api/households/shopping/lists/{id}/items` | POST | HIGH |
| `test_update_item` | `/api/households/shopping/items/{id}` | PUT | HIGH |
| `test_add_recipe_to_list` | `/api/households/shopping/lists/{id}/recipe` | POST | HIGH |

---

### Domain 7: Admin Operations

#### Integration Tests Required

| Test | Endpoint | Method | Priority |
|------|----------|--------|----------|
| `test_list_all_users` | `/api/admin/users` | GET | HIGH |
| `test_create_user_admin` | `/api/admin/users` | POST | HIGH |
| `test_delete_user_admin` | `/api/admin/users/{id}` | DELETE | MEDIUM |
| `test_list_all_groups` | `/api/admin/groups` | GET | HIGH |
| `test_server_info` | `/api/admin/about` | GET | HIGH |
| `test_backup_create` | `/api/admin/backups` | POST | HIGH |
| `test_backup_restore` | `/api/admin/backups/{id}/restore` | POST | HIGH |

---

## API Contract Testing

### Capture Response Snapshots

Before migration, capture response snapshots for all endpoints:

```python
# tests/pre_migration/capture_contracts.py

import json
from pathlib import Path

def capture_endpoint(client, method, endpoint, **kwargs):
    response = getattr(client, method)(endpoint, **kwargs)
    
    contract = {
        "endpoint": endpoint,
        "method": method.upper(),
        "status_code": response.status_code,
        "headers": dict(response.headers),
        "body": response.json() if response.content else None
    }
    
    # Save to file
    filename = endpoint.replace("/", "_").strip("_") + ".json"
    Path(f"contracts/{filename}").write_text(json.dumps(contract, indent=2))
```

### Contract Comparison

During migration, compare C# responses against captured contracts:

```csharp
// Compare response shape (not exact values)
public static void AssertMatchesContract(
    HttpResponseMessage response, 
    string contractPath)
{
    var contract = JsonSerializer.Deserialize<Contract>(
        File.ReadAllText(contractPath));
    
    Assert.Equal(contract.StatusCode, (int)response.StatusCode);
    
    var body = response.Content.ReadAsStringAsync().Result;
    AssertJsonShapeMatches(contract.Body, body);
}
```

---

## C# Test Framework Setup

### Recommended Tools

| Tool | Purpose |
|------|---------|
| **xUnit** | Test framework |
| **FluentAssertions** | Readable assertions |
| **NSubstitute** or **Moq** | Mocking |
| **WebApplicationFactory** | Integration testing |
| **Bogus** | Test data generation |
| **Respawn** | Database cleanup |
| **Testcontainers** | PostgreSQL testing |

### Project Structure

```
tests/
├── Mealie.Tests.Unit/
│   ├── Services/
│   │   ├── RecipeServiceTests.cs
│   │   ├── UserServiceTests.cs
│   │   └── ...
│   └── Repositories/
│       ├── RecipeRepositoryTests.cs
│       └── ...
├── Mealie.Tests.Integration/
│   ├── Api/
│   │   ├── RecipeApiTests.cs
│   │   ├── UserApiTests.cs
│   │   └── ...
│   └── Infrastructure/
│       └── CustomWebApplicationFactory.cs
└── Mealie.Tests.Contracts/
    ├── ContractValidator.cs
    └── Contracts/
        └── *.json
```

### Sample Test Template

```csharp
// Mealie.Tests.Unit/Services/RecipeServiceTests.cs
public class RecipeServiceTests
{
    private readonly IRecipeRepository _mockRepo;
    private readonly RecipeService _sut;
    
    public RecipeServiceTests()
    {
        _mockRepo = Substitute.For<IRecipeRepository>();
        _sut = new RecipeService(_mockRepo);
    }
    
    [Fact]
    public async Task GetBySlug_ValidSlug_ReturnsRecipe()
    {
        // Arrange
        var slug = "test-recipe";
        var expected = new Recipe { Slug = slug, Name = "Test Recipe" };
        _mockRepo.GetBySlugAsync(slug).Returns(expected);
        
        // Act
        var result = await _sut.GetBySlugAsync(slug);
        
        // Assert
        result.Should().NotBeNull();
        result.Slug.Should().Be(slug);
    }
    
    [Fact]
    public async Task GetBySlug_InvalidSlug_ReturnsNull()
    {
        // Arrange
        _mockRepo.GetBySlugAsync(Arg.Any<string>()).Returns((Recipe?)null);
        
        // Act
        var result = await _sut.GetBySlugAsync("nonexistent");
        
        // Assert
        result.Should().BeNull();
    }
}
```

### Integration Test Template

```csharp
// Mealie.Tests.Integration/Api/RecipeApiTests.cs
public class RecipeApiTests : IClassFixture<CustomWebApplicationFactory>
{
    private readonly HttpClient _client;
    private readonly CustomWebApplicationFactory _factory;
    
    public RecipeApiTests(CustomWebApplicationFactory factory)
    {
        _factory = factory;
        _client = factory.CreateClient();
    }
    
    [Fact]
    public async Task GetRecipes_Authenticated_ReturnsOk()
    {
        // Arrange
        await AuthenticateAsync();
        
        // Act
        var response = await _client.GetAsync("/api/recipes");
        
        // Assert
        response.StatusCode.Should().Be(HttpStatusCode.OK);
        var content = await response.Content.ReadFromJsonAsync<PaginatedResult<RecipeDto>>();
        content.Should().NotBeNull();
    }
    
    [Fact]
    public async Task CreateRecipe_ValidData_ReturnsCreated()
    {
        // Arrange
        await AuthenticateAsync();
        var recipe = new CreateRecipeDto { Name = "Test Recipe" };
        
        // Act
        var response = await _client.PostAsJsonAsync("/api/recipes", recipe);
        
        // Assert
        response.StatusCode.Should().Be(HttpStatusCode.Created);
    }
}
```

---

## Regression Testing Process

### During Migration

```
For each migrated domain:

1. Run existing Python tests
   └── Ensure all pass before migration

2. Implement C# equivalent
   └── Create unit tests first (TDD)
   └── Create integration tests
   
3. Run contract comparison
   └── Compare response shapes
   └── Compare status codes
   
4. Run full regression suite
   └── Both Python and C# tests
   
5. Mark domain as migrated
   └── Update progress document
```

### Post-Migration

```
1. Run complete C# test suite
2. Run E2E tests (Cypress)
3. Performance benchmarks
4. Security scan
5. Deploy to staging
6. Manual validation
7. Production rollout
```

---

## Test Metrics

### Coverage Targets

| Category | Target |
|----------|--------|
| Unit Tests | 80%+ line coverage |
| Integration Tests | 100% endpoint coverage |
| Contract Tests | 100% response shape coverage |
| E2E Tests | Critical user flows |

### Quality Gates

Before any domain is considered migrated:

- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] Contract comparison passes
- [ ] No regressions in existing tests
- [ ] Performance within 10% of Python baseline

---

## Related Documents

- [00-project-overview.md](00-project-overview.md)
- [01-migration-plan.md](01-migration-plan.md)
- [02-problematic-areas.md](02-problematic-areas.md)
- [04-migration-progress.md](04-migration-progress.md)
