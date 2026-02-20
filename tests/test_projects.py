import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_and_list_project(client: AsyncClient):
    # Register & login
    await client.post("/auth/register", json={
        "username": "bob", "email": "bob@x.com", "password": "pass"
    })
    login = await client.post("/auth/login", json={"username": "bob", "password": "pass"})
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create project
    resp = await client.post("/projects", json={"name": "API Project", "description": "Test project"}, headers=headers)
    assert resp.status_code == 201
    project_data = resp.json()
    assert project_data["name"] == "API Project"
    project_id = project_data["id"]

    # List projects
    resp = await client.get("/projects", headers=headers)
    assert resp.status_code == 200
    projects = resp.json()
    assert len(projects) == 1
    assert projects[0]["id"] == project_id
    assert projects[0]["name"] == "API Project"

@pytest.mark.asyncio
async def test_get_specific_project(client: AsyncClient):
    # Register & login
    await client.post("/auth/register", json={
        "username": "carol", "email": "carol@x.com", "password": "pass"
    })
    login = await client.post("/auth/login", json={"username": "carol", "password": "pass"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create project
    project_resp = await client.post("/projects", json={"name": "Test Project"}, headers=headers)
    project_id = project_resp.json()["id"]

    # Get specific project
    resp = await client.get(f"/projects/{project_id}", headers=headers)
    assert resp.status_code == 200
    project = resp.json()
    assert project["id"] == project_id
    assert project["name"] == "Test Project"

@pytest.mark.asyncio
async def test_get_nonexistent_project(client: AsyncClient):
    # Register & login
    await client.post("/auth/register", json={
        "username": "dave", "email": "dave@x.com", "password": "pass"
    })
    login = await client.post("/auth/login", json={"username": "dave", "password": "pass"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Try to get nonexistent project
    resp = await client.get("/projects/999", headers=headers)
    assert resp.status_code == 404

@pytest.mark.asyncio
async def test_create_project_unauthorized(client: AsyncClient):
    # Try to create project without authentication
    resp = await client.post("/projects", json={"name": "Test Project"})
    assert resp.status_code == 401
