from fastapi import HTTPException, status

from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.services.auth_service import AuthService


class AuthController:
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

    async def register(self, request: RegisterRequest) -> TokenResponse:
        try:
            result = await self.auth_service.register_company(
                company_name=request.company_name,
                username=request.username,
                password=request.password,
            )
            return TokenResponse(**result)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )

    async def login(self, request: LoginRequest) -> TokenResponse:
        try:
            result = await self.auth_service.login(
                company_name=request.company_name,
                username=request.username,
                password=request.password,
            )
            return TokenResponse(**result)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=str(e),
            )
