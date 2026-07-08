from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.admin import (
    AddEmployeeRequest,
    AddEmployeeResponse,
    EmployeeListResponse,
    EmployeeItem,
)
from app.services.admin_service import AdminService


class HRController:
    def __init__(self, admin_service: AdminService):
        self.admin_service = admin_service

    async def add_employee(self, request: AddEmployeeRequest, hr_user: User) -> AddEmployeeResponse:
        try:
            result = await self.admin_service.add_employee(
                company_id=hr_user.company_id,
                username=request.username,
                full_name=request.full_name,
                designation=request.designation,
                date_of_joining=request.date_of_joining,
                skillset=request.skillset,
            )
            return AddEmployeeResponse(**result)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )

    async def list_employees(self, hr_user: User) -> EmployeeListResponse:
        employees = await self.admin_service.list_employees(company_id=hr_user.company_id)
        return EmployeeListResponse(employees=[EmployeeItem(**e) for e in employees])
