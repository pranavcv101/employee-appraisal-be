from pydantic import BaseModel, field_validator


class SelfAppraisalRequest(BaseModel):
    lead_employee_id: str
    team_worked_in: str
    contributions: str
    challenges: str
    skills_improved: str
    feedback_acted_on: str
    additional_responsibilities: str
    future_goals: str


class SelfAppraisalResponse(BaseModel):
    id: str
    team_worked_in: str
    contributions: str
    challenges: str
    skills_improved: str
    feedback_acted_on: str
    additional_responsibilities: str
    future_goals: str
    submitted_at: str


class RatingItem(BaseModel):
    category: str
    item: str
    rating: int
    strengths: str | None = None
    improvement_needs: str | None = None
    reason_for_high_rating: str | None = None

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, v: int) -> int:
        if not 1 <= v <= 10:
            raise ValueError("Rating must be between 1 and 10")
        return v


class PerformanceRatingRequest(BaseModel):
    ratings: list[RatingItem]


class DevelopmentPlanItem(BaseModel):
    category: str
    individual_objectives: str
    development_plan: str


class AdditionalRemarksData(BaseModel):
    appraisee_remarks: str | None = None
    appraiser_remarks: str | None = None
    special_mentions: str | None = None


class MeetingCompleteRequest(BaseModel):
    development_plans: list[DevelopmentPlanItem]
    additional_remarks: AdditionalRemarksData


class MyAppraisalResponse(BaseModel):
    id: str
    cycle_name: str
    period_from: str
    period_to: str
    status: str
    has_self_appraisal: bool


class MyAppraisalListResponse(BaseModel):
    appraisals: list[MyAppraisalResponse]


class ReviewResponse(BaseModel):
    id: str
    cycle_name: str
    employee_name: str
    employee_code: str
    status: str


class ReviewListResponse(BaseModel):
    reviews: list[ReviewResponse]


class MeetingResponse(BaseModel):
    id: str
    cycle_name: str
    employee_name: str
    employee_code: str
    lead_id: str | None = None
    lead_name: str | None = None
    assigned_hr_id: str | None = None
    hr_name: str | None = None
    meeting_time: str
    status: str


class MeetingListResponse(BaseModel):
    meetings: list[MeetingResponse]
