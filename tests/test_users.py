import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient):
    # Register & login
    await client.post("/auth/register", json={
        "username": "testuser", "email": "test@example.com", "password": "password123"
    })
    login = await client.post("/auth/login", json={"username": "testuser", "password": "password123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Get current user
    resp = await client.get("/users/me", headers=headers)
    assert resp.status_code == 200
    user_data = resp.json()
    assert user_data["username"] == "testuser"
    assert user_data["email"] == "test@example.com"
    assert "id" in user_data
    assert "hashed_password" not in user_data  # Password should not be exposed

@pytest.mark.asyncio
async def test_get_current_user_unauthorized(client: AsyncClient):
    # Try to get current user without authentication
    resp = await client.get("/users/me")
    assert resp.status_code == 401

@pytest.mark.asyncio
async def test_list_users_as_regular_user(client: AsyncClient):
    # Register & login as regular user
    await client.post("/auth/register", json={
        "username": "regularuser", "email": "regular@example.com", "password": "password123"
    })
    login = await client.post("/auth/login", json={"username": "regularuser", "password": "password123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Regular users should not be able to list all users
    resp = await client.get("/users", headers=headers)
    assert resp.status_code == 403

@pytest.mark.asyncio
async def test_get_other_user_as_regular_user(client: AsyncClient):
    # Create first user
    await client.post("/auth/register", json={
        "username": "user1", "email": "user1@example.com", "password": "password123"
    })
    
    # Create second user
    await client.post("/auth/register", json={
        "username": "user2", "email": "user2@example.com", "password": "password123"
    })
    
    # Login as user1
    login = await client.post("/auth/login", json={"username": "user1", "password": "password123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # User1 should not be able to get user2's data
    resp = await client.get("/users/2", headers=headers)  # Assuming user2 has ID 2
    assert resp.status_code == 403

@pytest.mark.asyncio
async def test_get_user_profile(client: AsyncClient):
    # Register & login
    await client.post("/auth/register", json={
        "username": "profileuser", "email": "profile@example.com", "password": "password123"
    })
    login = await client.post("/auth/login", json={"username": "profileuser", "password": "password123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Get own profile
    resp = await client.get("/users/me", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["username"] == "profileuser"
    assert data["email"] == "profile@example.com"
    assert "is_active" in data
