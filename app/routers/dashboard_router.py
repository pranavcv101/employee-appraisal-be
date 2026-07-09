from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_admin, get_current_user, require_role
from app.controllers.dashboard_controller import DashboardController
from app.models.user import User
from app.repositories.dashboard_repository import DashboardRepository
from app.schemas.dashboard import (
    AdminStatsResponse,
    HRStatsResponse,
    EmployeeStatsResponse,
)
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


def _get_controller(db: AsyncSession = Depends(get_db)) -> DashboardController:
    """Build DashboardController with per-request dependencies."""
    dashboard_repo = DashboardRepository(db)
    dashboard_service = DashboardService(dashboard_repo)
    return DashboardController(dashboard_service)


@router.get("/admin/stats", response_model=AdminStatsResponse)
async def admin_stats(
    admin: User = Depends(require_admin),
    controller: DashboardController = Depends(_get_controller),
):
    """Aggregated statistics for the admin dashboard."""
    return await controller.get_admin_stats(admin)


@router.get("/hr/stats", response_model=HRStatsResponse)
async def hr_stats(
    user: User = Depends(require_role(["hr", "admin"])),
    controller: DashboardController = Depends(_get_controller),
):
    """Aggregated statistics for the HR dashboard."""
    return await controller.get_hr_stats(user)


@router.get("/employee/stats", response_model=EmployeeStatsResponse)
async def employee_stats(
    user: User = Depends(get_current_user),
    controller: DashboardController = Depends(_get_controller),
):
    """Personal statistics for the employee dashboard."""
    return await controller.get_employee_stats(user)
