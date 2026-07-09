from datetime import date

from pydantic import BaseModel


# --- Shared sub-schemas ---

class DesignationCount(BaseModel):
    designation: str
    count: int


class SkillsetCount(BaseModel):
    skillset: str
    count: int


class CycleSummary(BaseModel):
    total: int
    draft: int
    active: int
    completed: int


class RecentHire(BaseModel):
    full_name: str
    designation: str
    employee_id: str
    date_of_joining: str | None = None


class JoiningTrendItem(BaseModel):
    month: str
    count: int


class Headcount(BaseModel):
    total: int
    admin: int
    hr: int
    employee: int


# --- Admin Stats ---

class AdminStatsResponse(BaseModel):
    headcount: Headcount
    designation_distribution: list[DesignationCount]
    joining_trend: list[JoiningTrendItem]
    cycle_summary: CycleSummary
    recent_hires: list[RecentHire]


# --- HR Stats ---

class StatusBreakdown(BaseModel):
    status: str
    count: int


class CycleProgress(BaseModel):
    cycle_name: str
    total_participants: int
    status_breakdown: list[StatusBreakdown]


class CompletionRate(BaseModel):
    cycle_name: str
    completed_count: int
    total_count: int
    percentage: float


class CategoryRating(BaseModel):
    category: str
    avg_rating: float


class TopPerformer(BaseModel):
    employee_name: str
    designation: str
    employee_id: str
    avg_rating: float


class UpcomingMeeting(BaseModel):
    participant_id: str
    cycle_name: str
    employee_name: str
    lead_name: str | None = None
    hr_name: str | None = None
    meeting_time: str


class HRHeadcount(BaseModel):
    total_employees: int
    active_cycles: int


class HRStatsResponse(BaseModel):
    headcount: HRHeadcount
    active_cycle_progress: list[CycleProgress]
    completion_rate: list[CompletionRate]
    avg_ratings_by_category: list[CategoryRating]
    top_performers: list[TopPerformer]
    upcoming_meetings: list[UpcomingMeeting]
    designation_distribution: list[DesignationCount]
    skillset_distribution: list[SkillsetCount]


# --- Employee Stats ---

class EmployeeSummary(BaseModel):
    total_appraisals: int
    completed: int
    in_progress: int


class CycleHistoryItem(BaseModel):
    cycle_name: str
    period_from: str
    period_to: str
    status: str
    overall_avg_rating: float | None = None


class EmployeeStatsResponse(BaseModel):
    my_summary: EmployeeSummary
    my_ratings: list[CategoryRating]
    my_cycle_history: list[CycleHistoryItem]
    upcoming_meetings: list[UpcomingMeeting]
