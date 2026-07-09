import uuid
from datetime import datetime, timedelta

from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.appraisal_cycle import AppraisalCycle
from app.models.appraisal_participant import AppraisalParticipant
from app.core.constants import MEETING_DURATION_MINUTES


class CycleRepository:
    """Database access for appraisal cycles and participants."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_cycle(
        self, company_id: uuid.UUID, name: str, period_from, period_to, created_by: uuid.UUID
    ) -> AppraisalCycle:
        """Create a new appraisal cycle in draft status."""
        cycle = AppraisalCycle(
            company_id=company_id,
            name=name,
            period_from=period_from,
            period_to=period_to,
            created_by=created_by,
        )
        self.db.add(cycle)
        await self.db.flush()
        await self.db.refresh(cycle)
        return cycle

    async def find_by_id(self, cycle_id: uuid.UUID) -> AppraisalCycle | None:
        """Return a cycle by primary key."""
        result = await self.db.execute(
            select(AppraisalCycle).where(AppraisalCycle.id == cycle_id)
        )
        return result.scalar_one_or_none()

    async def find_all_by_company(self, company_id: uuid.UUID) -> list[AppraisalCycle]:
        """List cycles for a company, newest first."""
        result = await self.db.execute(
            select(AppraisalCycle)
            .where(AppraisalCycle.company_id == company_id)
            .order_by(AppraisalCycle.created_at.desc())
        )
        return list(result.scalars().all())

    async def update_status(self, cycle_id: uuid.UUID, status: str) -> None:
        """Update a cycle's status."""
        cycle = await self.find_by_id(cycle_id)
        if cycle:
            cycle.status = status
            await self.db.flush()

    async def add_participant(
        self, cycle_id: uuid.UUID, employee_id: uuid.UUID
    ) -> AppraisalParticipant:
        """Add an employee to a cycle."""
        participant = AppraisalParticipant(
            cycle_id=cycle_id,
            employee_id=employee_id,
        )
        self.db.add(participant)
        await self.db.flush()
        await self.db.refresh(participant)
        return participant

    async def find_participant_by_id(self, participant_id: uuid.UUID) -> AppraisalParticipant | None:
        """Return a participant with employee loaded."""
        result = await self.db.execute(
            select(AppraisalParticipant)
            .options(selectinload(AppraisalParticipant.employee))
            .where(AppraisalParticipant.id == participant_id)
        )
        return result.scalar_one_or_none()

    async def find_participants_by_cycle(self, cycle_id: uuid.UUID) -> list[AppraisalParticipant]:
        """List all participants in a cycle."""
        result = await self.db.execute(
            select(AppraisalParticipant)
            .options(selectinload(AppraisalParticipant.employee))
            .where(AppraisalParticipant.cycle_id == cycle_id)
        )
        return list(result.scalars().all())

    async def update_participant_status(self, participant_id: uuid.UUID, status: str) -> None:
        """Update a participant's workflow status."""
        participant = await self.find_participant_by_id(participant_id)
        if participant:
            participant.status = status
            await self.db.flush()

    async def check_meeting_conflict(
        self, hr_id: uuid.UUID, employee_id: uuid.UUID, proposed_time: datetime
    ) -> bool:
        """Return True if HR or employee already has a meeting in the time window."""
        window = timedelta(minutes=MEETING_DURATION_MINUTES)
        time_start = proposed_time - window
        time_end = proposed_time + window

        result = await self.db.execute(
            select(AppraisalParticipant).where(
                AppraisalParticipant.status == "meeting_scheduled",
                AppraisalParticipant.meeting_time.isnot(None),
                AppraisalParticipant.meeting_time >= time_start,
                AppraisalParticipant.meeting_time <= time_end,
                or_(
                    AppraisalParticipant.assigned_hr_id == hr_id,
                    AppraisalParticipant.employee_id == employee_id,
                    AppraisalParticipant.lead_id == employee_id,
                ),
            )
        )
        conflicting = result.scalars().all()
        return len(conflicting) > 0

    async def schedule_meeting(
        self, participant_id: uuid.UUID, hr_id: uuid.UUID, meeting_time: datetime
    ) -> None:
        """Assign HR, set meeting time, and move status to meeting_scheduled."""
        participant = await self.find_participant_by_id(participant_id)
        if participant:
            participant.assigned_hr_id = hr_id
            participant.meeting_time = meeting_time
            participant.status = "meeting_scheduled"
            await self.db.flush()

    async def find_participants_by_employee(self, employee_id: uuid.UUID) -> list[AppraisalParticipant]:
        """List appraisal participations for an employee, newest first."""
        result = await self.db.execute(
            select(AppraisalParticipant)
            .options(selectinload(AppraisalParticipant.cycle))
            .where(AppraisalParticipant.employee_id == employee_id)
            .order_by(AppraisalParticipant.created_at.desc())
        )
        return list(result.scalars().all())

    async def commit(self) -> None:
        """Commit the current transaction."""
        await self.db.commit()
