from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.dashboard import (
    AdminStatsResponse,
    HRStatsResponse,
    EmployeeStatsResponse,
)
from app.services.dashboard_service import DashboardService


class DashboardController:
    """HTTP layer for dashboard statistics endpoints."""

    def __init__(self, dashboard_service: DashboardService):
        self.dashboard_service = dashboard_service

    async def get_admin_stats(self, admin: User) -> AdminStatsResponse:
        """Return aggregated stats for the admin dashboard."""
        try:
            data = await self.dashboard_service.get_admin_stats(admin.company_id)
            return AdminStatsResponse(**data)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to fetch admin stats: {e}",
            )

    async def get_hr_stats(self, user: User) -> HRStatsResponse:
        """Return aggregated stats for the HR dashboard."""
        try:
            data = await self.dashboard_service.get_hr_stats(user.company_id)
            return HRStatsResponse(**data)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to fetch HR stats: {e}",
            )

    async def get_employee_stats(self, user: User) -> EmployeeStatsResponse:
        """Return personal stats for the employee dashboard."""
        try:
            data = await self.dashboard_service.get_employee_stats(user.id)
            return EmployeeStatsResponse(**data)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to fetch employee stats: {e}",
            )
