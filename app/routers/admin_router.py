import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_admin
from app.controllers.admin_controller import AdminController
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.admin import (
    AddHRRequest,
    AddHRResponse,
    AddEmployeeRequest,
    AddEmployeeResponse,
    HRListResponse,
    EmployeeListResponse,
)
from app.services.admin_service import AdminService

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _get_controller(db: AsyncSession = Depends(get_db)) -> AdminController:
    user_repo = UserRepository(db)
    admin_service = AdminService(user_repo)
    return AdminController(admin_service)


@router.post("/add-hr", response_model=AddHRResponse, status_code=status.HTTP_201_CREATED)
async def add_hr(
    request: AddHRRequest,
    admin: User = Depends(require_admin),
    controller: AdminController = Depends(_get_controller),
):
    return await controller.add_hr(request, admin)


@router.post("/add-employee", response_model=AddEmployeeResponse, status_code=status.HTTP_201_CREATED)
async def add_employee(
    request: AddEmployeeRequest,
    admin: User = Depends(require_admin),
    controller: AdminController = Depends(_get_controller),
):
    return await controller.add_employee(request, admin)


@router.get("/hrs", response_model=HRListResponse)
async def list_hrs(
    admin: User = Depends(require_admin),
    controller: AdminController = Depends(_get_controller),
):
    return await controller.list_hrs(admin)


@router.get("/employees", response_model=EmployeeListResponse)
async def list_employees(
    admin: User = Depends(require_admin),
    controller: AdminController = Depends(_get_controller),
):
    return await controller.list_employees(admin)


@router.delete("/hrs/{hr_id}", status_code=status.HTTP_200_OK)
async def remove_hr(
    hr_id: uuid.UUID,
    admin: User = Depends(require_admin),
    controller: AdminController = Depends(_get_controller),
):
    return await controller.remove_hr(hr_id, admin)
