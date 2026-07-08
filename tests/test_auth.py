import uuid

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_creates_company_and_admin(client: AsyncClient):
    unique = uuid.uuid4().hex[:8]
    res = await client.post("/api/auth/register", json={
        "company_name": f"NewCo-{unique}",
        "username": f"admin-{unique}",
        "password": "securepass",
    })
    assert res.status_code == 201
    data = res.json()
    assert data["access_token"]
    assert data["role"] == "admin"
    assert data["username"] == f"admin-{unique}"
    assert data["company_name"] == f"NewCo-{unique}"


@pytest.mark.asyncio
async def test_register_duplicate_company_fails(client: AsyncClient):
    unique = uuid.uuid4().hex[:8]
    payload = {
        "company_name": f"DupCo-{unique}",
        "username": f"admin-{unique}",
        "password": "securepass",
    }
    res1 = await client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = await client.post("/api/auth/register", json=payload)
    assert res2.status_code == 400


@pytest.mark.asyncio
async def test_login_with_valid_credentials(client: AsyncClient):
    unique = uuid.uuid4().hex[:8]
    await client.post("/api/auth/register", json={
        "company_name": f"LoginCo-{unique}",
        "username": f"admin-{unique}",
        "password": "testpass",
    })

    res = await client.post("/api/auth/login", json={
        "company_name": f"LoginCo-{unique}",
        "username": f"admin-{unique}",
        "password": "testpass",
    })
    assert res.status_code == 200
    assert res.json()["access_token"]


@pytest.mark.asyncio
async def test_login_with_wrong_password(client: AsyncClient):
    unique = uuid.uuid4().hex[:8]
    await client.post("/api/auth/register", json={
        "company_name": f"WrongPwCo-{unique}",
        "username": f"admin-{unique}",
        "password": "correctpass",
    })

    res = await client.post("/api/auth/login", json={
        "company_name": f"WrongPwCo-{unique}",
        "username": f"admin-{unique}",
        "password": "wrongpass",
    })
    assert res.status_code == 400
