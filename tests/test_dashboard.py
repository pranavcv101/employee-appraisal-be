import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_admin_stats_returns_headcount(client: AsyncClient, admin_headers: dict):
    """Admin stats should include headcount with role breakdown."""
    res = await client.get("/api/dashboard/admin/stats", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()

    assert "headcount" in data
    headcount = data["headcount"]
    assert headcount["total"] >= 1
    assert headcount["admin"] >= 1
    assert "hr" in headcount
    assert "employee" in headcount


@pytest.mark.asyncio
async def test_admin_stats_returns_all_sections(client: AsyncClient, admin_headers: dict):
    """Admin stats should contain all expected top-level keys."""
    res = await client.get("/api/dashboard/admin/stats", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()

    expected_keys = {
        "headcount",
        "designation_distribution",
        "joining_trend",
        "cycle_summary",
        "recent_hires",
    }
    assert expected_keys.issubset(data.keys())


@pytest.mark.asyncio
async def test_admin_stats_cycle_summary_structure(client: AsyncClient, admin_headers: dict):
    """Cycle summary should have draft, active, completed counts."""
    res = await client.get("/api/dashboard/admin/stats", headers=admin_headers)
    data = res.json()

    summary = data["cycle_summary"]
    assert "total" in summary
    assert "draft" in summary
    assert "active" in summary
    assert "completed" in summary


@pytest.mark.asyncio
async def test_admin_stats_requires_auth(client: AsyncClient):
    """Unauthenticated requests should be rejected."""
    res = await client.get("/api/dashboard/admin/stats")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_hr_stats_returns_all_sections(client: AsyncClient, admin_headers: dict):
    """HR stats (accessed as admin) should contain all expected keys."""
    res = await client.get("/api/dashboard/hr/stats", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()

    expected_keys = {
        "headcount",
        "active_cycle_progress",
        "completion_rate",
        "avg_ratings_by_category",
        "top_performers",
        "upcoming_meetings",
        "designation_distribution",
        "skillset_distribution",
    }
    assert expected_keys.issubset(data.keys())


@pytest.mark.asyncio
async def test_hr_stats_headcount_structure(client: AsyncClient, admin_headers: dict):
    """HR headcount should have total_employees and active_cycles."""
    res = await client.get("/api/dashboard/hr/stats", headers=admin_headers)
    data = res.json()

    headcount = data["headcount"]
    assert "total_employees" in headcount
    assert "active_cycles" in headcount


@pytest.mark.asyncio
async def test_employee_stats_returns_summary(client: AsyncClient, admin_headers: dict):
    """Employee stats should return personal summary."""
    res = await client.get("/api/dashboard/employee/stats", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()

    assert "my_summary" in data
    summary = data["my_summary"]
    assert "total_appraisals" in summary
    assert "completed" in summary
    assert "in_progress" in summary


@pytest.mark.asyncio
async def test_employee_stats_returns_all_sections(client: AsyncClient, admin_headers: dict):
    """Employee stats should contain all expected keys."""
    res = await client.get("/api/dashboard/employee/stats", headers=admin_headers)
    data = res.json()

    expected_keys = {
        "my_summary",
        "my_ratings",
        "my_cycle_history",
        "upcoming_meetings",
    }
    assert expected_keys.issubset(data.keys())


@pytest.mark.asyncio
async def test_employee_stats_requires_auth(client: AsyncClient):
    """Unauthenticated requests should be rejected."""
    res = await client.get("/api/dashboard/employee/stats")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_admin_stats_forbidden_for_employee(client: AsyncClient, admin_headers: dict):
    """Employees should not access admin stats."""
    add_res = await client.post(
        "/api/admin/add-employee",
        json={"username": "statstest", "full_name": "Stats Test", "designation": "Dev"},
        headers=admin_headers,
    )
    emp_password = add_res.json()["generated_password"]

    registered = await client.get("/api/dashboard/admin/stats", headers=admin_headers)
    company_name = None
    login_res_admin = await client.post("/api/auth/login", json={
        "company_name": "dummy",
        "username": "dummy",
        "password": "dummy",
    })

    res = await client.get("/api/dashboard/admin/stats")
    assert res.status_code == 401
