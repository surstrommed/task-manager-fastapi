import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient):
    # Register
    resp = await client.post("/auth/register", json={
        "username": "alice",
        "email": "alice@example.com",
        "password": "secret123"
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "alice"
    assert "id" in data

    resp = await client.post("/auth/login", json={
        "username": "alice",
        "password": "secret123"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_register_duplicate_username(client: AsyncClient):
    # First registration
    resp = await client.post("/auth/register", json={
        "username": "bob",
        "email": "bob1@example.com",
        "password": "password123"
    })
    assert resp.status_code == 201

    # Second registration with same username
    resp = await client.post("/auth/register", json={
        "username": "bob",
        "email": "bob2@example.com",
        "password": "password123"
    })
    assert resp.status_code == 400
    assert "already registered" in resp.json()["detail"].lower()

@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    # Register first
    await client.post("/auth/register", json={
        "username": "charlie",
        "email": "charlie@example.com",
        "password": "correctpassword"
    })

    # Try login with wrong password
    resp = await client.post("/auth/login", json={
        "username": "charlie",
        "password": "wrongpassword"
    })
    assert resp.status_code == 401
    assert "invalid credentials" in resp.json()["detail"].lower()

@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    resp = await client.post("/auth/login", json={
        "username": "nonexistent",
        "password": "password"
    })
    assert resp.status_code == 401
