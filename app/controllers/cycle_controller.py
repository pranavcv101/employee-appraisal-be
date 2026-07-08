import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.cycle_repository import CycleRepository
from app.repositories.user_repository import UserRepository
from app.services.cycle_service import CycleService
from app.schemas.cycle import (
    CreateCycleRequest,
    CycleResponse,
    CycleListResponse,
    AddParticipantsRequest,
    ParticipantListResponse,
    ScheduleMeetingRequest,
)


class CycleController:
    def __init__(self, db: AsyncSession):
        cycle_repo = CycleRepository(db)
        user_repo = UserRepository(db)
        self.service = CycleService(cycle_repo, user_repo)

    async def create_cycle(self, request: CreateCycleRequest, current_user: User) -> CycleResponse:
        return await self.service.create_cycle(request, current_user)

    async def list_cycles(self, current_user: User) -> CycleListResponse:
        cycles = await self.service.list_cycles(current_user)
        return CycleListResponse(cycles=cycles)

    async def add_participants(
        self, cycle_id: str, request: AddParticipantsRequest, current_user: User
    ) -> ParticipantListResponse:
        participants = await self.service.add_participants(
            uuid.UUID(cycle_id), request.employee_ids, current_user
        )
        return ParticipantListResponse(participants=participants)

    async def start_cycle(self, cycle_id: str, current_user: User) -> dict:
        return await self.service.start_cycle(uuid.UUID(cycle_id), current_user)

    async def list_participants(self, cycle_id: str, current_user: User) -> ParticipantListResponse:
        participants = await self.service.list_participants(uuid.UUID(cycle_id), current_user)
        return ParticipantListResponse(participants=participants)

    async def proceed(self, participant_id: str, current_user: User) -> dict:
        return await self.service.proceed_after_review(uuid.UUID(participant_id), current_user)

    async def schedule_meeting(
        self, participant_id: str, request: ScheduleMeetingRequest, current_user: User
    ) -> dict:
        return await self.service.schedule_meeting(
            uuid.UUID(participant_id), request, current_user
        )
