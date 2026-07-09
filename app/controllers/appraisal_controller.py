import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.appraisal_repository import AppraisalRepository
from app.repositories.user_repository import UserRepository
from app.services.appraisal_service import AppraisalService
from app.schemas.appraisal import (
    SelfAppraisalRequest,
    PerformanceRatingRequest,
    MeetingCompleteRequest,
    MyAppraisalListResponse,
    ReviewListResponse,
    MeetingListResponse,
)


class AppraisalController:
    """HTTP layer for employee portal appraisal endpoints."""

    def __init__(self, db: AsyncSession):
        appraisal_repo = AppraisalRepository(db)
        user_repo = UserRepository(db)
        self.service = AppraisalService(appraisal_repo, user_repo)

    async def get_my_appraisals(self, current_user: User) -> MyAppraisalListResponse:
        """List the current user's active appraisals."""
        appraisals = await self.service.get_my_appraisals(current_user)
        return MyAppraisalListResponse(appraisals=appraisals)

    async def get_appraisal_details(self, participant_id: str, current_user: User) -> dict:
        """Return full details for one appraisal."""
        return await self.service.get_appraisal_details(uuid.UUID(participant_id), current_user)

    async def submit_self_appraisal(
        self, participant_id: str, request: SelfAppraisalRequest, current_user: User
    ) -> dict:
        """Submit the self-appraisal form."""
        return await self.service.submit_self_appraisal(
            uuid.UUID(participant_id), request, current_user
        )

    async def get_reviews(self, current_user: User) -> ReviewListResponse:
        """List appraisals pending lead review."""
        reviews = await self.service.get_reviews(current_user)
        return ReviewListResponse(reviews=reviews)

    async def submit_performance_rating(
        self, participant_id: str, request: PerformanceRatingRequest, current_user: User
    ) -> dict:
        """Submit lead performance ratings."""
        return await self.service.submit_performance_rating(
            uuid.UUID(participant_id), request, current_user
        )

    async def get_meetings(self, current_user: User) -> MeetingListResponse:
        """List scheduled meetings for the current user."""
        meetings = await self.service.get_meetings(current_user)
        return MeetingListResponse(meetings=meetings)

    async def complete_meeting(
        self, participant_id: str, request: MeetingCompleteRequest, current_user: User
    ) -> dict:
        """Complete meeting with IDP and remarks."""
        return await self.service.complete_meeting(
            uuid.UUID(participant_id), request, current_user
        )
