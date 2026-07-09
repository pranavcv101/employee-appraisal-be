import uuid

from fastapi import HTTPException, status

from app.core.logging import logger
from app.core.constants import ALL_RATING_ITEMS, IDP_CATEGORIES
from app.repositories.appraisal_repository import AppraisalRepository
from app.repositories.user_repository import UserRepository
from app.models.user import User
from app.schemas.appraisal import (
    SelfAppraisalRequest,
    PerformanceRatingRequest,
    MeetingCompleteRequest,
    MyAppraisalResponse,
    ReviewResponse,
    MeetingResponse,
)


class AppraisalService:
    """Employee appraisal workflow: self-appraisal, lead review, and meetings."""

    def __init__(self, appraisal_repo: AppraisalRepository, user_repo: UserRepository):
        self.appraisal_repo = appraisal_repo
        self.user_repo = user_repo

    async def get_my_appraisals(self, current_user: User) -> list[MyAppraisalResponse]:
        """List appraisals assigned to the current employee."""
        participants = await self.appraisal_repo.find_active_appraisals_for_employee(current_user.id)
        return [
            MyAppraisalResponse(
                id=str(p.id),
                cycle_name=p.cycle.name if p.cycle else "",
                period_from=str(p.cycle.period_from) if p.cycle else "",
                period_to=str(p.cycle.period_to) if p.cycle else "",
                status=p.status,
                has_self_appraisal=p.self_appraisal is not None,
            )
            for p in participants
        ]

    async def get_appraisal_details(self, participant_id: uuid.UUID, current_user: User) -> dict:
        """Return full appraisal data for employee, assigned lead, or assigned HR."""
        participant = await self.appraisal_repo.find_participant_with_details(participant_id)
        if not participant:
            raise HTTPException(status_code=404, detail="Appraisal not found")
        allowed = (
            participant.employee_id == current_user.id
            or participant.lead_id == current_user.id
            or participant.assigned_hr_id == current_user.id
            or current_user.role in ("hr", "admin")
        )
        if not allowed:
            raise HTTPException(status_code=403, detail="Access denied")

        result = {
            "id": str(participant.id),
            "status": participant.status,
            "cycle_name": participant.cycle.name if participant.cycle else "",
            "employee_name": participant.employee.full_name if participant.employee else "",
            "employee_code": participant.employee.employee_id if participant.employee else "",
        }
        if participant.self_appraisal:
            sa = participant.self_appraisal
            result["self_appraisal"] = {
                "team_worked_in": sa.team_worked_in,
                "contributions": sa.contributions,
                "challenges": sa.challenges,
                "skills_improved": sa.skills_improved,
                "feedback_acted_on": sa.feedback_acted_on,
                "additional_responsibilities": sa.additional_responsibilities,
                "future_goals": sa.future_goals,
                "submitted_at": sa.submitted_at.isoformat(),
            }
        if participant.performance_ratings:
            result["performance_ratings"] = [
                {
                    "category": r.category,
                    "item": r.item,
                    "rating": r.rating,
                    "strengths": r.strengths,
                    "improvement_needs": r.improvement_needs,
                    "reason_for_high_rating": r.reason_for_high_rating,
                }
                for r in participant.performance_ratings
            ]
        if participant.development_plans:
            result["development_plans"] = [
                {
                    "category": dp.category,
                    "individual_objectives": dp.individual_objectives,
                    "development_plan": dp.development_plan,
                }
                for dp in participant.development_plans
            ]
        if participant.additional_remarks:
            ar = participant.additional_remarks
            result["additional_remarks"] = {
                "appraisee_remarks": ar.appraisee_remarks,
                "appraiser_remarks": ar.appraiser_remarks,
                "special_mentions": ar.special_mentions,
            }
        return result

    async def submit_self_appraisal(
        self, participant_id: uuid.UUID, request: SelfAppraisalRequest, current_user: User
    ) -> dict:
        """Submit section 1 and assign lead by employee ID."""
        participant = await self.appraisal_repo.find_participant_with_details(participant_id)
        if not participant:
            raise HTTPException(status_code=404, detail="Appraisal not found")
        if participant.employee_id != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied")
        if participant.status != "pending_self_appraisal":
            raise HTTPException(
                status_code=400,
                detail=f"Cannot submit: current status is {participant.status}",
            )

        lead_user = await self.user_repo.find_by_employee_id(
            current_user.company_id, request.lead_employee_id
        )
        if not lead_user:
            raise HTTPException(status_code=400, detail="Lead employee ID not found")

        await self.appraisal_repo.update_participant_lead(participant_id, lead_user.id)

        data = {
            "team_worked_in": request.team_worked_in,
            "contributions": request.contributions,
            "challenges": request.challenges,
            "skills_improved": request.skills_improved,
            "feedback_acted_on": request.feedback_acted_on,
            "additional_responsibilities": request.additional_responsibilities,
            "future_goals": request.future_goals,
        }
        await self.appraisal_repo.create_self_appraisal(participant_id, data)
        await self.appraisal_repo.update_participant_status(participant_id, "self_appraisal_submitted")
        await self.appraisal_repo.commit()

        logger.info("Self appraisal submitted by %s for participant %s", current_user.username, participant_id)
        return {"message": "Self appraisal submitted", "status": "self_appraisal_submitted"}

    async def get_reviews(self, current_user: User) -> list[ReviewResponse]:
        """List appraisals the current user must review as lead."""
        participants = await self.appraisal_repo.find_reviews_for_lead(current_user.id)
        return [
            ReviewResponse(
                id=str(p.id),
                cycle_name=p.cycle.name if p.cycle else "",
                employee_name=p.employee.full_name if p.employee else "",
                employee_code=p.employee.employee_id if p.employee else "",
                status=p.status,
            )
            for p in participants
        ]

    async def submit_performance_rating(
        self, participant_id: uuid.UUID, request: PerformanceRatingRequest, current_user: User
    ) -> dict:
        """Submit section 2 ratings as the assigned lead."""
        participant = await self.appraisal_repo.find_participant_with_details(participant_id)
        if not participant:
            raise HTTPException(status_code=404, detail="Appraisal not found")
        if participant.lead_id != current_user.id:
            raise HTTPException(status_code=403, detail="Only the assigned lead can submit ratings")
        if participant.status != "lead_reviewing":
            raise HTTPException(
                status_code=400,
                detail=f"Cannot submit ratings: current status is {participant.status}",
            )

        valid_items = {(cat, item) for cat, item in ALL_RATING_ITEMS}
        for r in request.ratings:
            if (r.category, r.item) not in valid_items:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid rating item: {r.category}/{r.item}",
                )

        ratings_data = [r.model_dump() for r in request.ratings]
        await self.appraisal_repo.create_performance_ratings(participant_id, ratings_data)
        await self.appraisal_repo.update_participant_status(participant_id, "lead_reviewed")
        await self.appraisal_repo.commit()

        logger.info("Performance ratings submitted by lead %s for participant %s", current_user.username, participant_id)
        return {"message": "Performance ratings submitted", "status": "lead_reviewed"}

    async def get_meetings(self, current_user: User) -> list[MeetingResponse]:
        """List scheduled meetings involving the current user."""
        participants = await self.appraisal_repo.find_meetings_for_user(current_user.id)
        results = []
        for p in participants:
            hr_name = None
            if p.assigned_hr_id:
                hr_user = await self.user_repo.find_by_id(p.assigned_hr_id)
                hr_name = hr_user.full_name if hr_user else None
            results.append(
                MeetingResponse(
                    id=str(p.id),
                    cycle_name=p.cycle.name if p.cycle else "",
                    employee_name=p.employee.full_name if p.employee else "",
                    employee_code=p.employee.employee_id if p.employee else "",
                    lead_id=str(p.lead_id) if p.lead_id else None,
                    lead_name=p.lead.full_name if p.lead else None,
                    assigned_hr_id=str(p.assigned_hr_id) if p.assigned_hr_id else None,
                    hr_name=hr_name,
                    meeting_time=p.meeting_time.isoformat() if p.meeting_time else "",
                    status=p.status,
                )
            )
        return results

    async def complete_meeting(
        self, participant_id: uuid.UUID, request: MeetingCompleteRequest, current_user: User
    ) -> dict:
        """Submit IDP and remarks during meeting; marks appraisal completed."""
        participant = await self.appraisal_repo.find_participant_with_details(participant_id)
        if not participant:
            raise HTTPException(status_code=404, detail="Appraisal not found")
        if participant.lead_id != current_user.id:
            raise HTTPException(status_code=403, detail="Only the lead can complete the meeting")
        if participant.status != "meeting_scheduled":
            raise HTTPException(
                status_code=400,
                detail=f"Cannot complete: current status is {participant.status}",
            )

        for dp in request.development_plans:
            if dp.category not in IDP_CATEGORIES:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid IDP category: {dp.category}. Must be one of {IDP_CATEGORIES}",
                )

        plans_data = [dp.model_dump() for dp in request.development_plans]
        await self.appraisal_repo.create_development_plans(participant_id, plans_data)

        remarks_data = request.additional_remarks.model_dump()
        await self.appraisal_repo.create_additional_remarks(participant_id, remarks_data)

        await self.appraisal_repo.update_participant_status(participant_id, "completed")
        await self.appraisal_repo.commit()

        logger.info("Meeting completed for participant %s by lead %s", participant_id, current_user.username)
        return {"message": "Meeting completed", "status": "completed"}
