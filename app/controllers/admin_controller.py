import uuid

from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.admin import (
    AddHRRequest,
    AddHRResponse,
    AddEmployeeRequest,
    AddEmployeeResponse,
    HRListResponse,
    HRItem,
    EmployeeListResponse,
    EmployeeItem,
)
from app.services.admin_service import AdminService


class AdminController:
    """HTTP layer for admin dashboard endpoints."""

    def __init__(self, admin_service: AdminService):
        self.admin_service = admin_service

    async def add_hr(self, request: AddHRRequest, admin: User) -> AddHRResponse:
        """Create an HR account for the admin's company."""
        try:
            result = await self.admin_service.add_hr(
                company_id=admin.company_id,
                username=request.username,
                full_name=request.full_name,
                designation=request.designation,
                date_of_joining=request.date_of_joining,
            )
            return AddHRResponse(**result)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )

    async def add_employee(self, request: AddEmployeeRequest, admin: User) -> AddEmployeeResponse:
        """Create an employee account for the admin's company."""
        try:
            result = await self.admin_service.add_employee(
                company_id=admin.company_id,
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

    async def list_hrs(self, admin: User) -> HRListResponse:
        """List HR users in the admin's company."""
        hrs = await self.admin_service.list_hrs(company_id=admin.company_id)
        return HRListResponse(hr_list=[HRItem(**h) for h in hrs])

    async def list_employees(self, admin: User) -> EmployeeListResponse:
        """List all users in the admin's company."""
        employees = await self.admin_service.list_employees(company_id=admin.company_id)
        return EmployeeListResponse(employees=[EmployeeItem(**e) for e in employees])

    async def remove_hr(self, hr_id: uuid.UUID, admin: User) -> dict:
        """Remove an HR user from the company."""
        try:
            await self.admin_service.remove_hr(
                company_id=admin.company_id,
                hr_id=hr_id,
            )
            return {"message": "HR removed successfully"}
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e),
            )
        except PermissionError as e:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=str(e),
            )
