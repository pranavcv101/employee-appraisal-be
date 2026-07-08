import uuid

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_cycle(client: AsyncClient, admin_headers: dict):
    # Admin also has hr role access for cycle management
    res = await client.post(
        "/api/hr/cycles",
        json={"name": "Q1 2026", "period_from": "2026-01-01", "period_to": "2026-03-31"},
        headers=admin_headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "Q1 2026"
    assert data["status"] == "draft"


@pytest.mark.asyncio
async def test_list_cycles(client: AsyncClient, admin_headers: dict):
    await client.post(
        "/api/hr/cycles",
        json={"name": "List Test Cycle", "period_from": "2026-04-01", "period_to": "2026-06-30"},
        headers=admin_headers,
    )
    res = await client.get("/api/hr/cycles", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data["cycles"]) >= 1


@pytest.mark.asyncio
async def test_start_cycle(client: AsyncClient, admin_headers: dict):
    create_res = await client.post(
        "/api/hr/cycles",
        json={"name": "StartMe", "period_from": "2026-01-01", "period_to": "2026-06-30"},
        headers=admin_headers,
    )
    cycle_id = create_res.json()["id"]

    res = await client.post(f"/api/hr/cycles/{cycle_id}/start", headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["status"] == "active"


@pytest.mark.asyncio
async def test_add_participants_to_cycle(client: AsyncClient, admin_headers: dict):
    # Create employee
    emp_res = await client.post(
        "/api/admin/add-employee",
        json={"username": "cycleEmp", "full_name": "Cycle Emp", "designation": "Dev"},
        headers=admin_headers,
    )
    emp_id = emp_res.json()["id"]

    # Create cycle
    cycle_res = await client.post(
        "/api/hr/cycles",
        json={"name": "ParticipantCycle", "period_from": "2026-01-01", "period_to": "2026-12-31"},
        headers=admin_headers,
    )
    cycle_id = cycle_res.json()["id"]

    # Add participant
    res = await client.post(
        f"/api/hr/cycles/{cycle_id}/participants",
        json={"employee_ids": [emp_id]},
        headers=admin_headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data["participants"]) == 1
    assert data["participants"][0]["employee_name"] == "Cycle Emp"


@pytest.mark.asyncio
async def test_cannot_start_non_draft_cycle(client: AsyncClient, admin_headers: dict):
    create_res = await client.post(
        "/api/hr/cycles",
        json={"name": "AlreadyStarted", "period_from": "2026-01-01", "period_to": "2026-06-30"},
        headers=admin_headers,
    )
    cycle_id = create_res.json()["id"]

    await client.post(f"/api/hr/cycles/{cycle_id}/start", headers=admin_headers)
    res = await client.post(f"/api/hr/cycles/{cycle_id}/start", headers=admin_headers)
    assert res.status_code == 400
