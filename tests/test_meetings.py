import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_schedule_meeting_requires_lead_reviewed_status(client: AsyncClient, admin_headers: dict):
    # Create employee
    emp_res = await client.post(
        "/api/admin/add-employee",
        json={"username": "meetingemp", "full_name": "Meeting Emp", "designation": "Dev"},
        headers=admin_headers,
    )
    emp_data = emp_res.json()

    # Create cycle
    cycle_res = await client.post(
        "/api/hr/cycles",
        json={"name": "MeetingCycle", "period_from": "2026-01-01", "period_to": "2026-12-31"},
        headers=admin_headers,
    )
    cycle_id = cycle_res.json()["id"]

    # Add participant
    part_res = await client.post(
        f"/api/hr/cycles/{cycle_id}/participants",
        json={"employee_ids": [emp_data["id"]]},
        headers=admin_headers,
    )
    participant_id = part_res.json()["participants"][0]["id"]

    # Try to schedule meeting (should fail - status is pending_self_appraisal, not lead_reviewed)
    res = await client.post(
        f"/api/hr/participants/{participant_id}/schedule-meeting",
        json={"hr_id": emp_data["id"], "meeting_time": "2026-07-15T10:00:00"},
        headers=admin_headers,
    )
    assert res.status_code == 400


@pytest.mark.asyncio
async def test_proceed_requires_self_appraisal_submitted(client: AsyncClient, admin_headers: dict):
    # Create employee
    emp_res = await client.post(
        "/api/admin/add-employee",
        json={"username": "procedemp", "full_name": "Proced Emp", "designation": "Dev"},
        headers=admin_headers,
    )
    emp_data = emp_res.json()

    # Create cycle
    cycle_res = await client.post(
        "/api/hr/cycles",
        json={"name": "ProceedCycle", "period_from": "2026-01-01", "period_to": "2026-12-31"},
        headers=admin_headers,
    )
    cycle_id = cycle_res.json()["id"]

    # Add participant
    part_res = await client.post(
        f"/api/hr/cycles/{cycle_id}/participants",
        json={"employee_ids": [emp_data["id"]]},
        headers=admin_headers,
    )
    participant_id = part_res.json()["participants"][0]["id"]

    # Try to proceed (should fail - status is pending_self_appraisal, not self_appraisal_submitted)
    res = await client.post(
        f"/api/hr/participants/{participant_id}/proceed",
        headers=admin_headers,
    )
    assert res.status_code == 400


@pytest.mark.asyncio
async def test_get_meetings_empty(client: AsyncClient, admin_headers: dict):
    res = await client.get("/api/employee/meetings", headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["meetings"] == []
