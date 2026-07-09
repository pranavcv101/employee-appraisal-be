from datetime import date

from pydantic import BaseModel


class AddHRRequest(BaseModel):
    username: str
    full_name: str = ""
    designation: str = ""
    date_of_joining: date | None = None


class AddHRResponse(BaseModel):
    id: str
    username: str
    employee_id: str
    generated_password: str
    message: str = "Share this password with the HR. It will not be shown again."


class AddEmployeeRequest(BaseModel):
    username: str
    full_name: str
    designation: str
    date_of_joining: date | None = None
    skillset: str | None = None


class AddEmployeeResponse(BaseModel):
    id: str
    username: str
    employee_id: str
    generated_password: str
    message: str = "Share this password with the employee. It will not be shown again."


class HRItem(BaseModel):
    id: str
    username: str
    employee_id: str
    full_name: str
    created_at: str


class EmployeeItem(BaseModel):
    id: str
    username: str
    employee_id: str
    full_name: str
    designation: str
    role: str
    created_at: str


class HRListResponse(BaseModel):
    hr_list: list[HRItem]


class EmployeeListResponse(BaseModel):
    employees: list[EmployeeItem]


class AppraisalHistoryItem(BaseModel):
    participant_id: str
    cycle_id: str
    cycle_name: str
    period_from: str
    period_to: str
    cycle_status: str
    participant_status: str
    meeting_time: str | None = None


class EmployeeDetailResponse(BaseModel):
    id: str
    username: str
    employee_id: str
    full_name: str
    designation: str
    role: str
    date_of_joining: str | None = None
    skillset: str | None = None
    created_at: str
    appraisal_history: list[AppraisalHistoryItem]
