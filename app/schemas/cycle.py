from datetime import date, datetime

from pydantic import BaseModel


class CreateCycleRequest(BaseModel):
    name: str
    period_from: date
    period_to: date


class CycleResponse(BaseModel):
    id: str
    name: str
    period_from: date
    period_to: date
    status: str
    created_at: str


class CycleListResponse(BaseModel):
    cycles: list[CycleResponse]


class AddParticipantsRequest(BaseModel):
    employee_ids: list[str]


class ParticipantResponse(BaseModel):
    id: str
    employee_id: str
    employee_name: str
    employee_code: str
    designation: str
    lead_id: str | None = None
    lead_name: str | None = None
    assigned_hr_id: str | None = None
    status: str
    meeting_time: str | None = None


class ParticipantListResponse(BaseModel):
    participants: list[ParticipantResponse]


class ProceedRequest(BaseModel):
    pass


class ScheduleMeetingRequest(BaseModel):
    hr_id: str
    meeting_time: datetime
