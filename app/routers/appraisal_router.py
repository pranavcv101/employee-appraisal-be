from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.controllers.appraisal_controller import AppraisalController
from app.schemas.appraisal import (
    SelfAppraisalRequest,
    PerformanceRatingRequest,
    MeetingCompleteRequest,
    MyAppraisalListResponse,
    ReviewListResponse,
    MeetingListResponse,
)

router = APIRouter(prefix="/api/employee", tags=["Employee Portal"])


@router.get("/my-appraisals", response_model=MyAppraisalListResponse)
async def get_my_appraisals(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the current user's appraisals."""
    controller = AppraisalController(db)
    return await controller.get_my_appraisals(current_user)


@router.get("/my-appraisals/{participant_id}")
async def get_appraisal_details(
    participant_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full details for one appraisal."""
    controller = AppraisalController(db)
    return await controller.get_appraisal_details(participant_id, current_user)


@router.post("/my-appraisals/{participant_id}/self-appraisal")
async def submit_self_appraisal(
    participant_id: str,
    request: SelfAppraisalRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit the self-appraisal form (section 1)."""
    controller = AppraisalController(db)
    return await controller.submit_self_appraisal(participant_id, request, current_user)


@router.get("/reviews", response_model=ReviewListResponse)
async def get_reviews(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List appraisals pending lead review."""
    controller = AppraisalController(db)
    return await controller.get_reviews(current_user)


@router.post("/reviews/{participant_id}/performance-rating")
async def submit_performance_rating(
    participant_id: str,
    request: PerformanceRatingRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit lead performance ratings (section 2)."""
    controller = AppraisalController(db)
    return await controller.submit_performance_rating(participant_id, request, current_user)


@router.get("/meetings", response_model=MeetingListResponse)
async def get_meetings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List scheduled meetings for the current user."""
    controller = AppraisalController(db)
    return await controller.get_meetings(current_user)


@router.post("/meetings/{participant_id}/complete")
async def complete_meeting(
    participant_id: str,
    request: MeetingCompleteRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Complete meeting with IDP and remarks (sections 3–4)."""
    controller = AppraisalController(db)
    return await controller.complete_meeting(participant_id, request, current_user)
