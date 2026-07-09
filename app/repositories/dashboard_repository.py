import uuid
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, func, case, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.appraisal_cycle import AppraisalCycle
from app.models.appraisal_participant import AppraisalParticipant
from app.models.performance_rating import PerformanceRating


class DashboardRepository:
    """Read-only aggregation queries for dashboard statistics."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # --- Headcount ---

    async def get_role_counts(self, company_id: uuid.UUID) -> dict[str, int]:
        """Count users by role within a company."""
        result = await self.db.execute(
            select(User.role, func.count(User.id))
            .where(User.company_id == company_id)
            .group_by(User.role)
        )
        counts = {"admin": 0, "hr": 0, "employee": 0}
        for role, count in result.all():
            counts[role] = count
        total = sum(counts.values())
        return {"total": total, **counts}

    # --- Designation distribution ---

    async def get_designation_distribution(
        self, company_id: uuid.UUID
    ) -> list[dict]:
        """Count employees per designation."""
        result = await self.db.execute(
            select(User.designation, func.count(User.id).label("count"))
            .where(
                User.company_id == company_id,
                User.designation != "",
            )
            .group_by(User.designation)
            .order_by(func.count(User.id).desc())
        )
        return [{"designation": row[0], "count": row[1]} for row in result.all()]

    # --- Skillset distribution ---

    async def get_skillset_distribution(
        self, company_id: uuid.UUID
    ) -> list[dict]:
        """Count employees per skillset."""
        result = await self.db.execute(
            select(User.skillset, func.count(User.id).label("count"))
            .where(
                User.company_id == company_id,
                User.skillset.isnot(None),
                User.skillset != "",
            )
            .group_by(User.skillset)
            .order_by(func.count(User.id).desc())
        )
        return [{"skillset": row[0], "count": row[1]} for row in result.all()]

    # --- Joining trend (last 12 months) ---

    async def get_joining_trend(
        self, company_id: uuid.UUID
    ) -> list[dict]:
        """Count employees who joined per month over the last 12 months."""
        twelve_months_ago = (
            datetime.now(timezone.utc) - timedelta(days=365)
        ).date()

        result = await self.db.execute(
            select(User.date_of_joining, User.id)
            .where(
                User.company_id == company_id,
                User.date_of_joining.isnot(None),
                User.date_of_joining >= twelve_months_ago,
            )
        )
        rows = result.all()

        monthly: dict[str, int] = {}
        for doj, _ in rows:
            key = doj.strftime("%Y-%m")
            monthly[key] = monthly.get(key, 0) + 1

        return [
            {"month": k, "count": v}
            for k, v in sorted(monthly.items())
        ]

    # --- Cycle summary ---

    async def get_cycle_summary(self, company_id: uuid.UUID) -> dict:
        """Count cycles by status."""
        result = await self.db.execute(
            select(AppraisalCycle.status, func.count(AppraisalCycle.id))
            .where(AppraisalCycle.company_id == company_id)
            .group_by(AppraisalCycle.status)
        )
        counts = {"draft": 0, "active": 0, "completed": 0}
        for status, count in result.all():
            counts[status] = count
        total = sum(counts.values())
        return {"total": total, **counts}

    # --- Recent hires ---

    async def get_recent_hires(
        self, company_id: uuid.UUID, limit: int = 5
    ) -> list[dict]:
        """Return the most recently created users."""
        result = await self.db.execute(
            select(User)
            .where(User.company_id == company_id)
            .order_by(User.created_at.desc())
            .limit(limit)
        )
        users = result.scalars().all()
        return [
            {
                "full_name": u.full_name,
                "designation": u.designation,
                "employee_id": u.employee_id,
                "date_of_joining": u.date_of_joining.isoformat() if u.date_of_joining else None,
            }
            for u in users
        ]

    # --- Active cycle progress ---

    async def get_active_cycle_progress(
        self, company_id: uuid.UUID
    ) -> list[dict]:
        """For each active cycle, return participant status breakdown."""
        cycles = await self.db.execute(
            select(AppraisalCycle)
            .where(
                AppraisalCycle.company_id == company_id,
                AppraisalCycle.status == "active",
            )
        )
        active_cycles = cycles.scalars().all()

        results = []
        for cycle in active_cycles:
            status_result = await self.db.execute(
                select(
                    AppraisalParticipant.status,
                    func.count(AppraisalParticipant.id),
                )
                .where(AppraisalParticipant.cycle_id == cycle.id)
                .group_by(AppraisalParticipant.status)
            )
            breakdown = [
                {"status": row[0], "count": row[1]}
                for row in status_result.all()
            ]
            total = sum(item["count"] for item in breakdown)
            results.append({
                "cycle_name": cycle.name,
                "total_participants": total,
                "status_breakdown": breakdown,
            })
        return results

    # --- Completion rate per cycle ---

    async def get_completion_rates(
        self, company_id: uuid.UUID
    ) -> list[dict]:
        """Return completion percentage for each cycle."""
        result = await self.db.execute(
            select(
                AppraisalCycle.name,
                func.count(AppraisalParticipant.id).label("total"),
                func.count(
                    case(
                        (AppraisalParticipant.status == "completed", AppraisalParticipant.id),
                    )
                ).label("completed"),
            )
            .join(
                AppraisalParticipant,
                AppraisalParticipant.cycle_id == AppraisalCycle.id,
            )
            .where(AppraisalCycle.company_id == company_id)
            .group_by(AppraisalCycle.id, AppraisalCycle.name)
            .order_by(AppraisalCycle.created_at.desc())
        )
        return [
            {
                "cycle_name": row[0],
                "total_count": row[1],
                "completed_count": row[2],
                "percentage": round((row[2] / row[1]) * 100, 1) if row[1] > 0 else 0,
            }
            for row in result.all()
        ]

    # --- Average ratings by category ---

    async def get_avg_ratings_by_category(
        self, company_id: uuid.UUID
    ) -> list[dict]:
        """Average performance rating per category from completed appraisals."""
        result = await self.db.execute(
            select(
                PerformanceRating.category,
                func.round(func.avg(PerformanceRating.rating), 1).label("avg_rating"),
            )
            .join(
                AppraisalParticipant,
                PerformanceRating.participant_id == AppraisalParticipant.id,
            )
            .join(
                AppraisalCycle,
                AppraisalParticipant.cycle_id == AppraisalCycle.id,
            )
            .where(
                AppraisalCycle.company_id == company_id,
                AppraisalParticipant.status == "completed",
            )
            .group_by(PerformanceRating.category)
            .order_by(PerformanceRating.category)
        )
        return [
            {"category": row[0], "avg_rating": float(row[1])}
            for row in result.all()
        ]

    # --- Top performers ---

    async def get_top_performers(
        self, company_id: uuid.UUID, limit: int = 5
    ) -> list[dict]:
        """Top N employees by average rating across completed appraisals."""
        result = await self.db.execute(
            select(
                User.full_name,
                User.designation,
                User.employee_id,
                func.round(func.avg(PerformanceRating.rating), 1).label("avg_rating"),
            )
            .join(
                AppraisalParticipant,
                AppraisalParticipant.employee_id == User.id,
            )
            .join(
                PerformanceRating,
                PerformanceRating.participant_id == AppraisalParticipant.id,
            )
            .join(
                AppraisalCycle,
                AppraisalParticipant.cycle_id == AppraisalCycle.id,
            )
            .where(
                AppraisalCycle.company_id == company_id,
                AppraisalParticipant.status == "completed",
            )
            .group_by(User.id, User.full_name, User.designation, User.employee_id)
            .order_by(func.avg(PerformanceRating.rating).desc())
            .limit(limit)
        )
        return [
            {
                "employee_name": row[0],
                "designation": row[1],
                "employee_id": row[2],
                "avg_rating": float(row[3]),
            }
            for row in result.all()
        ]

    # --- Upcoming meetings ---

    async def get_upcoming_meetings(
        self, company_id: uuid.UUID, limit: int = 5
    ) -> list[dict]:
        """Next N scheduled meetings for the company."""
        now = datetime.now(timezone.utc)

        employee_alias = User.__table__.alias("emp")
        lead_alias = User.__table__.alias("lead")
        hr_alias = User.__table__.alias("hr")

        result = await self.db.execute(
            select(
                AppraisalParticipant.id.label("participant_id"),
                AppraisalCycle.name.label("cycle_name"),
                employee_alias.c.full_name.label("employee_name"),
                lead_alias.c.full_name.label("lead_name"),
                hr_alias.c.full_name.label("hr_name"),
                AppraisalParticipant.meeting_time,
            )
            .join(
                AppraisalCycle,
                AppraisalParticipant.cycle_id == AppraisalCycle.id,
            )
            .join(
                employee_alias,
                AppraisalParticipant.employee_id == employee_alias.c.id,
            )
            .outerjoin(
                lead_alias,
                AppraisalParticipant.lead_id == lead_alias.c.id,
            )
            .outerjoin(
                hr_alias,
                AppraisalParticipant.assigned_hr_id == hr_alias.c.id,
            )
            .where(
                AppraisalCycle.company_id == company_id,
                AppraisalParticipant.status == "meeting_scheduled",
                AppraisalParticipant.meeting_time.isnot(None),
                AppraisalParticipant.meeting_time >= now,
            )
            .order_by(AppraisalParticipant.meeting_time.asc())
            .limit(limit)
        )
        return [
            {
                "participant_id": str(row.participant_id),
                "cycle_name": row.cycle_name,
                "employee_name": row.employee_name,
                "lead_name": row.lead_name,
                "hr_name": row.hr_name,
                "meeting_time": row.meeting_time.isoformat() if row.meeting_time else None,
            }
            for row in result.all()
        ]

    # --- Employee-specific: personal ratings ---

    async def get_employee_ratings(
        self, user_id: uuid.UUID
    ) -> list[dict]:
        """Average rating per category for a specific employee across completed cycles."""
        result = await self.db.execute(
            select(
                PerformanceRating.category,
                func.round(func.avg(PerformanceRating.rating), 1).label("avg_rating"),
            )
            .join(
                AppraisalParticipant,
                PerformanceRating.participant_id == AppraisalParticipant.id,
            )
            .where(
                AppraisalParticipant.employee_id == user_id,
                AppraisalParticipant.status == "completed",
            )
            .group_by(PerformanceRating.category)
            .order_by(PerformanceRating.category)
        )
        return [
            {"category": row[0], "avg_rating": float(row[1])}
            for row in result.all()
        ]

    # --- Employee-specific: cycle history ---

    async def get_employee_cycle_history(
        self, user_id: uuid.UUID
    ) -> list[dict]:
        """List all cycles an employee participated in, with overall avg rating."""
        result = await self.db.execute(
            select(
                AppraisalCycle.name,
                AppraisalCycle.period_from,
                AppraisalCycle.period_to,
                AppraisalParticipant.status,
                func.round(func.avg(PerformanceRating.rating), 1).label("avg_rating"),
            )
            .join(
                AppraisalParticipant,
                AppraisalParticipant.cycle_id == AppraisalCycle.id,
            )
            .outerjoin(
                PerformanceRating,
                PerformanceRating.participant_id == AppraisalParticipant.id,
            )
            .where(AppraisalParticipant.employee_id == user_id)
            .group_by(
                AppraisalCycle.id,
                AppraisalCycle.name,
                AppraisalCycle.period_from,
                AppraisalCycle.period_to,
                AppraisalParticipant.status,
            )
            .order_by(AppraisalCycle.period_from.desc())
        )
        return [
            {
                "cycle_name": row[0],
                "period_from": row[1].isoformat(),
                "period_to": row[2].isoformat(),
                "status": row[3],
                "overall_avg_rating": float(row[4]) if row[4] is not None else None,
            }
            for row in result.all()
        ]

    # --- Employee-specific: appraisal summary counts ---

    async def get_employee_appraisal_summary(
        self, user_id: uuid.UUID
    ) -> dict:
        """Count total, completed, and in-progress appraisals for an employee."""
        result = await self.db.execute(
            select(
                func.count(AppraisalParticipant.id).label("total"),
                func.count(
                    case(
                        (AppraisalParticipant.status == "completed", AppraisalParticipant.id),
                    )
                ).label("completed"),
            )
            .where(AppraisalParticipant.employee_id == user_id)
        )
        row = result.one()
        total = row[0]
        completed = row[1]
        return {
            "total_appraisals": total,
            "completed": completed,
            "in_progress": total - completed,
        }

    # --- Employee-specific: upcoming meetings ---

    async def get_employee_upcoming_meetings(
        self, user_id: uuid.UUID, limit: int = 5
    ) -> list[dict]:
        """Upcoming meetings where the user is employee, lead, or assigned HR."""
        now = datetime.now(timezone.utc)

        employee_alias = User.__table__.alias("emp")
        lead_alias = User.__table__.alias("lead")
        hr_alias = User.__table__.alias("hr")

        result = await self.db.execute(
            select(
                AppraisalParticipant.id.label("participant_id"),
                AppraisalCycle.name.label("cycle_name"),
                employee_alias.c.full_name.label("employee_name"),
                lead_alias.c.full_name.label("lead_name"),
                hr_alias.c.full_name.label("hr_name"),
                AppraisalParticipant.meeting_time,
            )
            .join(
                AppraisalCycle,
                AppraisalParticipant.cycle_id == AppraisalCycle.id,
            )
            .join(
                employee_alias,
                AppraisalParticipant.employee_id == employee_alias.c.id,
            )
            .outerjoin(
                lead_alias,
                AppraisalParticipant.lead_id == lead_alias.c.id,
            )
            .outerjoin(
                hr_alias,
                AppraisalParticipant.assigned_hr_id == hr_alias.c.id,
            )
            .where(
                AppraisalParticipant.status == "meeting_scheduled",
                AppraisalParticipant.meeting_time.isnot(None),
                AppraisalParticipant.meeting_time >= now,
                or_(
                    AppraisalParticipant.employee_id == user_id,
                    AppraisalParticipant.lead_id == user_id,
                    AppraisalParticipant.assigned_hr_id == user_id,
                ),
            )
            .order_by(AppraisalParticipant.meeting_time.asc())
            .limit(limit)
        )
        return [
            {
                "participant_id": str(row.participant_id),
                "cycle_name": row.cycle_name,
                "employee_name": row.employee_name,
                "lead_name": row.lead_name,
                "hr_name": row.hr_name,
                "meeting_time": row.meeting_time.isoformat() if row.meeting_time else None,
            }
            for row in result.all()
        ]
