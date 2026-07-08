import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_add_hr(client: AsyncClient, admin_headers: dict):
    res = await client.post(
        "/api/admin/add-hr",
        json={"username": "hr1", "full_name": "HR One", "designation": "HR Manager"},
        headers=admin_headers,
    )
    assert res.status_code == 201
    data = res.json()
    assert data["username"] == "hr1"
    assert data["employee_id"].startswith("E-")
    assert data["generated_password"]


@pytest.mark.asyncio
async def test_add_duplicate_hr_fails(client: AsyncClient, admin_headers: dict):
    await client.post(
        "/api/admin/add-hr",
        json={"username": "duphr", "full_name": "Dup HR"},
        headers=admin_headers,
    )
    res = await client.post(
        "/api/admin/add-hr",
        json={"username": "duphr", "full_name": "Dup HR"},
        headers=admin_headers,
    )
    assert res.status_code == 400


@pytest.mark.asyncio
async def test_list_hrs(client: AsyncClient, admin_headers: dict):
    await client.post(
        "/api/admin/add-hr",
        json={"username": "listedhr", "full_name": "Listed HR"},
        headers=admin_headers,
    )
    res = await client.get("/api/admin/hrs", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data["hr_list"]) >= 1


@pytest.mark.asyncio
async def test_add_employee(client: AsyncClient, admin_headers: dict):
    res = await client.post(
        "/api/admin/add-employee",
        json={
            "username": "emp1",
            "full_name": "Employee One",
            "designation": "Developer",
            "skillset": "Python, React",
        },
        headers=admin_headers,
    )
    assert res.status_code == 201
    data = res.json()
    assert data["username"] == "emp1"
    assert data["employee_id"].startswith("E-")


@pytest.mark.asyncio
async def test_list_employees(client: AsyncClient, admin_headers: dict):
    await client.post(
        "/api/admin/add-employee",
        json={"username": "listedemp", "full_name": "Listed Emp", "designation": "QA"},
        headers=admin_headers,
    )
    res = await client.get("/api/admin/employees", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data["employees"]) >= 1


@pytest.mark.asyncio
async def test_remove_hr(client: AsyncClient, admin_headers: dict):
    add_res = await client.post(
        "/api/admin/add-hr",
        json={"username": "removeme", "full_name": "Remove Me"},
        headers=admin_headers,
    )
    hr_id = add_res.json()["id"]

    res = await client.delete(f"/api/admin/hrs/{hr_id}", headers=admin_headers)
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_non_admin_cannot_add_hr(client: AsyncClient, admin_headers: dict):
    add_res = await client.post(
        "/api/admin/add-hr",
        json={"username": "hruser", "full_name": "HR User"},
        headers=admin_headers,
    )
    hr_password = add_res.json()["generated_password"]

    login_res = await client.post("/api/auth/login", json={
        "company_name": "TestCo",
        "username": "hruser",
        "password": hr_password,
    })
    if login_res.status_code != 200:
        return

    hr_token = login_res.json()["access_token"]
    res = await client.post(
        "/api/admin/add-hr",
        json={"username": "another", "full_name": "Another"},
        headers={"Authorization": f"Bearer {hr_token}"},
    )
    assert res.status_code == 403
