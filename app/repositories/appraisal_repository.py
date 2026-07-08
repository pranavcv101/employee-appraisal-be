import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.appraisal_participant import AppraisalParticipant
from app.models.self_appraisal import SelfAppraisal
from app.models.performance_rating import PerformanceRating
from app.models.development_plan import DevelopmentPlan
from app.models.additional_remark import AdditionalRemark


class AppraisalRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_active_appraisals_for_employee(
        self, user_id: uuid.UUID
    ) -> list[AppraisalParticipant]:
        result = await self.db.execute(
            select(AppraisalParticipant)
            .options(
                selectinload(AppraisalParticipant.cycle),
                selectinload(AppraisalParticipant.self_appraisal),
            )
            .where(AppraisalParticipant.employee_id == user_id)
            .order_by(AppraisalParticipant.created_at.desc())
        )
        return list(result.scalars().all())

    async def find_reviews_for_lead(self, lead_id: uuid.UUID) -> list[AppraisalParticipant]:
        result = await self.db.execute(
            select(AppraisalParticipant)
            .options(
                selectinload(AppraisalParticipant.cycle),
                selectinload(AppraisalParticipant.employee),
                selectinload(AppraisalParticipant.self_appraisal),
            )
            .where(
                AppraisalParticipant.lead_id == lead_id,
                AppraisalParticipant.status.in_(["lead_reviewing", "meeting_scheduled"]),
            )
        )
        return list(result.scalars().all())

    async def find_meetings_for_user(self, user_id: uuid.UUID) -> list[AppraisalParticipant]:
        result = await self.db.execute(
            select(AppraisalParticipant)
            .options(
                selectinload(AppraisalParticipant.cycle),
                selectinload(AppraisalParticipant.employee),
                selectinload(AppraisalParticipant.lead),
            )
            .where(
                AppraisalParticipant.status == "meeting_scheduled",
                AppraisalParticipant.meeting_time.isnot(None),
                (AppraisalParticipant.employee_id == user_id)
                | (AppraisalParticipant.lead_id == user_id)
                | (AppraisalParticipant.assigned_hr_id == user_id),
            )
        )
        return list(result.scalars().all())

    async def find_participant_with_details(
        self, participant_id: uuid.UUID
    ) -> AppraisalParticipant | None:
        result = await self.db.execute(
            select(AppraisalParticipant)
            .options(
                selectinload(AppraisalParticipant.cycle),
                selectinload(AppraisalParticipant.employee),
                selectinload(AppraisalParticipant.lead),
                selectinload(AppraisalParticipant.self_appraisal),
                selectinload(AppraisalParticipant.performance_ratings),
                selectinload(AppraisalParticipant.development_plans),
                selectinload(AppraisalParticipant.additional_remarks),
            )
            .where(AppraisalParticipant.id == participant_id)
        )
        return result.scalar_one_or_none()

    async def create_self_appraisal(
        self, participant_id: uuid.UUID, data: dict
    ) -> SelfAppraisal:
        sa_record = SelfAppraisal(participant_id=participant_id, **data)
        self.db.add(sa_record)
        await self.db.flush()
        await self.db.refresh(sa_record)
        return sa_record

    async def create_performance_ratings(
        self, participant_id: uuid.UUID, ratings: list[dict]
    ) -> list[PerformanceRating]:
        records = []
        for r in ratings:
            record = PerformanceRating(participant_id=participant_id, **r)
            self.db.add(record)
            records.append(record)
        await self.db.flush()
        return records

    async def create_development_plans(
        self, participant_id: uuid.UUID, plans: list[dict]
    ) -> list[DevelopmentPlan]:
        records = []
        for p in plans:
            record = DevelopmentPlan(participant_id=participant_id, **p)
            self.db.add(record)
            records.append(record)
        await self.db.flush()
        return records

    async def create_additional_remarks(
        self, participant_id: uuid.UUID, data: dict
    ) -> AdditionalRemark:
        record = AdditionalRemark(participant_id=participant_id, **data)
        self.db.add(record)
        await self.db.flush()
        await self.db.refresh(record)
        return record

    async def update_participant_lead(
        self, participant_id: uuid.UUID, lead_id: uuid.UUID
    ) -> None:
        result = await self.db.execute(
            select(AppraisalParticipant).where(AppraisalParticipant.id == participant_id)
        )
        participant = result.scalar_one_or_none()
        if participant:
            participant.lead_id = lead_id
            await self.db.flush()

    async def update_participant_status(
        self, participant_id: uuid.UUID, status: str
    ) -> None:
        result = await self.db.execute(
            select(AppraisalParticipant).where(AppraisalParticipant.id == participant_id)
        )
        participant = result.scalar_one_or_none()
        if participant:
            participant.status = status
            await self.db.flush()

    async def commit(self) -> None:
        await self.db.commit()
