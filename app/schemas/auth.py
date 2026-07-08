from pydantic import BaseModel


class RegisterRequest(BaseModel):
    company_name: str
    username: str
    password: str


class LoginRequest(BaseModel):
    company_name: str
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str
    company_name: str


class AddHRRequest(BaseModel):
    username: str


class AddHRResponse(BaseModel):
    username: str
    generated_password: str
    message: str = "Share this password with the HR. It will not be shown again."
