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
    user_id: str
    role: str
    username: str
    company_name: str
