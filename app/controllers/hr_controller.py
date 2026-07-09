import uuid

from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.admin import (
    AddEmployeeRequest,
    AddEmployeeResponse,
    EmployeeListResponse,
    EmployeeDetailResponse,
    AppraisalHistoryItem,
    EmployeeItem,
)
from app.services.admin_service import AdminService
from app.repositories.cycle_repository import CycleRepository


class HRController:
    """HTTP layer for HR employee management endpoints."""

    def __init__(self, admin_service: AdminService, cycle_repo: CycleRepository | None = None):
        self.admin_service = admin_service
        self.cycle_repo = cycle_repo

    async def add_employee(self, request: AddEmployeeRequest, hr_user: User) -> AddEmployeeResponse:
        """Create an employee in the HR user's company."""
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
        """List all users in the HR user's company."""
        employees = await self.admin_service.list_employees(company_id=hr_user.company_id)
        return EmployeeListResponse(employees=[EmployeeItem(**e) for e in employees])

    async def get_employee_detail(self, employee_id: str, hr_user: User) -> EmployeeDetailResponse:
        """Return employee profile and appraisal cycle history."""
        try:
            detail = await self.admin_service.get_employee_detail(
                company_id=hr_user.company_id,
                user_id=uuid.UUID(employee_id),
            )
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

        history: list[AppraisalHistoryItem] = []
        if self.cycle_repo:
            participants = await self.cycle_repo.find_participants_by_employee(
                uuid.UUID(employee_id)
            )
            for p in participants:
                cycle = p.cycle
                history.append(AppraisalHistoryItem(
                    participant_id=str(p.id),
                    cycle_id=str(cycle.id),
                    cycle_name=cycle.name,
                    period_from=cycle.period_from.isoformat(),
                    period_to=cycle.period_to.isoformat(),
                    cycle_status=cycle.status,
                    participant_status=p.status,
                    meeting_time=p.meeting_time.isoformat() if p.meeting_time else None,
                ))

        return EmployeeDetailResponse(**detail, appraisal_history=history)

    async def remove_employee(self, employee_id: str, hr_user: User) -> dict:
        """Remove an employee from the company."""
        try:
            await self.admin_service.remove_employee(
                company_id=hr_user.company_id,
                user_id=uuid.UUID(employee_id),
            )
            return {"message": "Employee removed successfully"}
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
        except PermissionError as e:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
