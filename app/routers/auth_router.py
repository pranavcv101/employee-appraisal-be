from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.controllers.auth_controller import AuthController
from app.repositories.company_repository import CompanyRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _get_controller(db: AsyncSession = Depends(get_db)) -> AuthController:
    """Build AuthController with per-request dependencies."""
    company_repo = CompanyRepository(db)
    user_repo = UserRepository(db)
    auth_service = AuthService(company_repo, user_repo)
    return AuthController(auth_service)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    controller: AuthController = Depends(_get_controller),
):
    """Register a new company and admin account."""
    return await controller.register(request)


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    controller: AuthController = Depends(_get_controller),
):
    """Sign in with company name, username or employee ID, and password."""
    return await controller.login(request)
