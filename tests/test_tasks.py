import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_task_in_project(client: AsyncClient):
    # Setup user + project
    await client.post("/auth/register", json={
        "username": "carol", "email": "c@x.com", "password": "pass"
    })
    login = await client.post("/auth/login", json={"username": "carol", "password": "pass"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    project = (await client.post("/projects", json={"name": "Test Project"}, headers=headers)).json()

    # Create task
    resp = await client.post("/tasks", json={
        "title": "Write docs",
        "description": "Write documentation for the project",
        "project_id": project["id"]
    }, headers=headers)
    assert resp.status_code == 201
    task_data = resp.json()
    assert task_data["title"] == "Write docs"
    assert task_data["project_id"] == project["id"]
    assert task_data["status"] == "todo"

@pytest.mark.asyncio
async def test_create_task_nonexistent_project(client: AsyncClient):
    # Setup user
    await client.post("/auth/register", json={
        "username": "eve", "email": "eve@x.com", "password": "pass"
    })
    login = await client.post("/auth/login", json={"username": "eve", "password": "pass"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Try to create task for nonexistent project
    resp = await client.post("/tasks", json={
        "title": "Test Task",
        "project_id": 999
    }, headers=headers)
    assert resp.status_code == 404
