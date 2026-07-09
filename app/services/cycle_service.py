import uuid
from datetime import datetime

from fastapi import HTTPException, status

from app.core.logging import logger
from app.repositories.cycle_repository import CycleRepository
from app.repositories.user_repository import UserRepository
from app.models.user import User
from app.schemas.cycle import (
    CreateCycleRequest,
    CycleResponse,
    ParticipantResponse,
    ScheduleMeetingRequest,
)


class CycleService:
    """Appraisal cycle lifecycle and meeting scheduling."""

    def __init__(self, cycle_repo: CycleRepository, user_repo: UserRepository):
        self.cycle_repo = cycle_repo
        self.user_repo = user_repo

    async def create_cycle(self, request: CreateCycleRequest, current_user: User) -> CycleResponse:
        """Create a draft appraisal cycle."""
        if current_user.role not in ("hr", "admin"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only HR/Admin can create cycles")

        cycle = await self.cycle_repo.create_cycle(
            company_id=current_user.company_id,
            name=request.name,
            period_from=request.period_from,
            period_to=request.period_to,
            created_by=current_user.id,
        )
        await self.cycle_repo.commit()
        logger.info("Cycle created: %s by %s", cycle.name, current_user.username)
        return CycleResponse(
            id=str(cycle.id),
            name=cycle.name,
            period_from=cycle.period_from,
            period_to=cycle.period_to,
            status=cycle.status,
            created_at=cycle.created_at.isoformat(),
        )

    async def list_cycles(self, current_user: User) -> list[CycleResponse]:
        """List appraisal cycles for the user's company."""
        cycles = await self.cycle_repo.find_all_by_company(current_user.company_id)
        return [
            CycleResponse(
                id=str(c.id),
                name=c.name,
                period_from=c.period_from,
                period_to=c.period_to,
                status=c.status,
                created_at=c.created_at.isoformat(),
            )
            for c in cycles
        ]

    async def add_participants(
        self, cycle_id: uuid.UUID, employee_ids: list[str], current_user: User
    ) -> list[ParticipantResponse]:
        """Add employees to a cycle; skips invalid or out-of-company IDs."""
        cycle = await self.cycle_repo.find_by_id(cycle_id)
        if not cycle:
            raise HTTPException(status_code=404, detail="Cycle not found")
        if cycle.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Access denied")

        participants = []
        for emp_id_str in employee_ids:
            emp_id = uuid.UUID(emp_id_str)
            user = await self.user_repo.find_by_id(emp_id)
            if not user or user.company_id != current_user.company_id:
                continue
            participant = await self.cycle_repo.add_participant(cycle_id, emp_id)
            participants.append(
                ParticipantResponse(
                    id=str(participant.id),
                    employee_id=str(user.id),
                    employee_name=user.full_name,
                    employee_code=user.employee_id,
                    designation=user.designation,
                    status=participant.status,
                )
            )
        await self.cycle_repo.commit()
        logger.info("Added %d participants to cycle %s", len(participants), cycle.name)
        return participants

    async def start_cycle(self, cycle_id: uuid.UUID, current_user: User) -> dict:
        """Activate a draft cycle so appraisals can begin."""
        cycle = await self.cycle_repo.find_by_id(cycle_id)
        if not cycle:
            raise HTTPException(status_code=404, detail="Cycle not found")
        if cycle.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Access denied")
        if cycle.status != "draft":
            raise HTTPException(status_code=400, detail="Cycle is not in draft status")

        await self.cycle_repo.update_status(cycle_id, "active")
        await self.cycle_repo.commit()
        logger.info("Cycle started: %s", cycle.name)
        return {"message": "Cycle started", "status": "active"}

    async def list_participants(
        self, cycle_id: uuid.UUID, current_user: User
    ) -> list[ParticipantResponse]:
        """List participants in a cycle with lead and meeting info."""
        cycle = await self.cycle_repo.find_by_id(cycle_id)
        if not cycle:
            raise HTTPException(status_code=404, detail="Cycle not found")
        if cycle.company_id != current_user.company_id:
            raise HTTPException(status_code=403, detail="Access denied")

        participants = await self.cycle_repo.find_participants_by_cycle(cycle_id)
        results = []
        for p in participants:
            lead_name = None
            if p.lead_id:
                lead_user = await self.user_repo.find_by_id(p.lead_id)
                lead_name = lead_user.full_name if lead_user else None
            results.append(
                ParticipantResponse(
                    id=str(p.id),
                    employee_id=str(p.employee_id),
                    employee_name=p.employee.full_name if p.employee else "",
                    employee_code=p.employee.employee_id if p.employee else "",
                    designation=p.employee.designation if p.employee else "",
                    lead_id=str(p.lead_id) if p.lead_id else None,
                    lead_name=lead_name,
                    assigned_hr_id=str(p.assigned_hr_id) if p.assigned_hr_id else None,
                    status=p.status,
                    meeting_time=p.meeting_time.isoformat() if p.meeting_time else None,
                )
            )
        return results

    async def proceed_after_review(
        self, participant_id: uuid.UUID, current_user: User
    ) -> dict:
        """Move participant from self_appraisal_submitted to lead_reviewing."""
        participant = await self.cycle_repo.find_participant_by_id(participant_id)
        if not participant:
            raise HTTPException(status_code=404, detail="Participant not found")
        if participant.status != "self_appraisal_submitted":
            raise HTTPException(
                status_code=400,
                detail=f"Cannot proceed: current status is {participant.status}",
            )

        participant.status = "lead_reviewing"
        await self.cycle_repo.commit()
        logger.info("HR proceeded for participant %s -> lead_reviewing", participant_id)
        return {"message": "Proceeded to lead review", "status": "lead_reviewing"}

    async def schedule_meeting(
        self, participant_id: uuid.UUID, request: ScheduleMeetingRequest, current_user: User
    ) -> dict:
        """Schedule IDP meeting after lead review; rejects conflicting times."""
        participant = await self.cycle_repo.find_participant_by_id(participant_id)
        if not participant:
            raise HTTPException(status_code=404, detail="Participant not found")
        if participant.status != "lead_reviewed":
            raise HTTPException(
                status_code=400,
                detail=f"Cannot schedule meeting: current status is {participant.status}",
            )

        hr_id = uuid.UUID(request.hr_id)
        has_conflict = await self.cycle_repo.check_meeting_conflict(
            hr_id=hr_id,
            employee_id=participant.employee_id,
            proposed_time=request.meeting_time,
        )
        if has_conflict:
            logger.warn(
                "Meeting conflict detected for participant %s at %s",
                participant_id,
                request.meeting_time,
            )
            raise HTTPException(
                status_code=409,
                detail="Meeting time conflicts with an existing meeting for the HR or employee",
            )

        await self.cycle_repo.schedule_meeting(participant_id, hr_id, request.meeting_time)
        await self.cycle_repo.commit()
        logger.info("Meeting scheduled for participant %s at %s", participant_id, request.meeting_time)
        return {"message": "Meeting scheduled", "status": "meeting_scheduled"}
