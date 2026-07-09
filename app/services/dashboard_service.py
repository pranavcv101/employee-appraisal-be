import uuid

from app.core.logging import logger
from app.repositories.dashboard_repository import DashboardRepository


class DashboardService:
    """Aggregates dashboard statistics scoped by company or user."""

    def __init__(self, dashboard_repo: DashboardRepository):
        self.dashboard_repo = dashboard_repo

    async def get_admin_stats(self, company_id: uuid.UUID) -> dict:
        """Gather all admin dashboard statistics."""
        headcount = await self.dashboard_repo.get_role_counts(company_id)
        designation_distribution = await self.dashboard_repo.get_designation_distribution(company_id)
        joining_trend = await self.dashboard_repo.get_joining_trend(company_id)
        cycle_summary = await self.dashboard_repo.get_cycle_summary(company_id)
        recent_hires = await self.dashboard_repo.get_recent_hires(company_id)

        logger.info("Admin stats fetched for company %s", company_id)
        return {
            "headcount": headcount,
            "designation_distribution": designation_distribution,
            "joining_trend": joining_trend,
            "cycle_summary": cycle_summary,
            "recent_hires": recent_hires,
        }

    async def get_hr_stats(self, company_id: uuid.UUID) -> dict:
        """Gather all HR dashboard statistics."""
        role_counts = await self.dashboard_repo.get_role_counts(company_id)
        cycle_summary = await self.dashboard_repo.get_cycle_summary(company_id)
        active_cycle_progress = await self.dashboard_repo.get_active_cycle_progress(company_id)
        completion_rate = await self.dashboard_repo.get_completion_rates(company_id)
        avg_ratings = await self.dashboard_repo.get_avg_ratings_by_category(company_id)
        top_performers = await self.dashboard_repo.get_top_performers(company_id)
        upcoming_meetings = await self.dashboard_repo.get_upcoming_meetings(company_id)
        designation_distribution = await self.dashboard_repo.get_designation_distribution(company_id)
        skillset_distribution = await self.dashboard_repo.get_skillset_distribution(company_id)

        logger.info("HR stats fetched for company %s", company_id)
        return {
            "headcount": {
                "total_employees": role_counts["total"],
                "active_cycles": cycle_summary["active"],
            },
            "active_cycle_progress": active_cycle_progress,
            "completion_rate": completion_rate,
            "avg_ratings_by_category": avg_ratings,
            "top_performers": top_performers,
            "upcoming_meetings": upcoming_meetings,
            "designation_distribution": designation_distribution,
            "skillset_distribution": skillset_distribution,
        }

    async def get_employee_stats(self, user_id: uuid.UUID) -> dict:
        """Gather personal dashboard statistics for an employee."""
        summary = await self.dashboard_repo.get_employee_appraisal_summary(user_id)
        ratings = await self.dashboard_repo.get_employee_ratings(user_id)
        cycle_history = await self.dashboard_repo.get_employee_cycle_history(user_id)
        upcoming_meetings = await self.dashboard_repo.get_employee_upcoming_meetings(user_id)

        logger.info("Employee stats fetched for user %s", user_id)
        return {
            "my_summary": summary,
            "my_ratings": ratings,
            "my_cycle_history": cycle_history,
            "upcoming_meetings": upcoming_meetings,
        }
