from pydantic import BaseModel


class AddHRRequest(BaseModel):
    username: str


class AddHRResponse(BaseModel):
    id: str
    username: str
    generated_password: str
    message: str = "Share this password with the HR. It will not be shown again."


class HRItem(BaseModel):
    id: str
    username: str
    created_at: str


class HRListResponse(BaseModel):
    hr_list: list[HRItem]
