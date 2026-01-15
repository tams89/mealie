import pytest
import httpx
from typing import Generator
import os

# Configuration
BASE_URL = os.getenv("TEST_API_URL", "http://localhost:9000")
ADMIN_EMAIL = "changeme@example.com"
ADMIN_PASSWORD = "MyPassword"

@pytest.fixture(scope="session")
def api_client() -> Generator[httpx.Client, None, None]:
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as client:
        yield client

@pytest.fixture(scope="session")
def auth_token(api_client) -> str:
    # 1. Login
    login_data = {"username": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    response = api_client.post("/api/auth/token", data=login_data)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token = response.json().get("access_token")
    assert token is not None
    return token

@pytest.fixture(scope="session")
def auth_header(auth_token) -> dict:
    return {"Authorization": f"Bearer {auth_token}"}

class TestSystem:
    def test_version(self, api_client):
        response = api_client.get("/api/app/about")
        assert response.status_code == 200
        # Check structure only, not values as they might differ
        assert "version" in response.json()

class TestAuth:
    def test_users_me(self, api_client, auth_header):
        response = api_client.get("/api/users/me", headers=auth_header)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == ADMIN_EMAIL

class TestRecipeLifecycle:
    @pytest.fixture
    def new_recipe_slug(self, api_client, auth_header) -> Generator[str, None, None]:
        # Create
        recipe_data = {
            "name": "Integration Test Recipe C# Migration",
            "description": "Created by regression suite",
            "recipeYield": "2 Servings"
        }
        response = api_client.post("/api/recipes", json=recipe_data, headers=auth_header)
        assert response.status_code == 201
        slug = response.json() # Returns slug string or object containing slug?
         # NOTE: Need to verify exact response format of POST /recipes
        
        # If it returns a string, good. If object, adjust.
        # Assuming string (slug) based on typical REST patterns or object
        # Validating response type is part of the test.
        assert isinstance(slug, str)
        
        yield slug
        
        # Cleanup
        api_client.delete(f"/api/recipes/{slug}", headers=auth_header)

    def test_create_read_update_delete(self, api_client, auth_header, new_recipe_slug):
        slug = new_recipe_slug
        
        # Read
        response = api_client.get(f"/api/recipes/{slug}", headers=auth_header)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Integration Test Recipe C# Migration"
        
        # Update
        update_data = data.copy()
        update_data["description"] = "Updated Description"
        response = api_client.put(f"/api/recipes/{slug}", json=update_data, headers=auth_header)
        assert response.status_code == 200
        
        # Verify Update
        response = api_client.get(f"/api/recipes/{slug}", headers=auth_header)
        assert response.json()["description"] == "Updated Description"

