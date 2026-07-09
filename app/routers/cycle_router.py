from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.controllers.cycle_controller import CycleController
from app.controllers.hr_controller import HRController
from app.repositories.user_repository import UserRepository
from app.repositories.cycle_repository import CycleRepository
from app.schemas.admin import (
    AddEmployeeRequest,
    AddEmployeeResponse,
    EmployeeListResponse,
    EmployeeDetailResponse,
)
from app.services.admin_service import AdminService
from app.schemas.cycle import (
    CreateCycleRequest,
    CycleResponse,
    CycleListResponse,
    AddParticipantsRequest,
    ParticipantListResponse,
    ScheduleMeetingRequest,
)

router = APIRouter(prefix="/api/hr", tags=["HR"])


def _get_hr_controller(db: AsyncSession = Depends(get_db)) -> HRController:
    """Build HRController with per-request dependencies."""
    user_repo = UserRepository(db)
    admin_service = AdminService(user_repo)
    cycle_repo = CycleRepository(db)
    return HRController(admin_service, cycle_repo)


@router.get("/employees", response_model=EmployeeListResponse)
async def list_employees(
    current_user: User = Depends(require_role(["hr", "admin"])),
    controller: HRController = Depends(_get_hr_controller),
):
    """List all users in the company."""
    return await controller.list_employees(current_user)


@router.post("/employees", response_model=AddEmployeeResponse, status_code=status.HTTP_201_CREATED)
async def add_employee(
    request: AddEmployeeRequest,
    current_user: User = Depends(require_role(["hr", "admin"])),
    controller: HRController = Depends(_get_hr_controller),
):
    """Add a new employee to the company."""
    return await controller.add_employee(request, current_user)


@router.get("/employees/{employee_id}", response_model=EmployeeDetailResponse)
async def get_employee_detail(
    employee_id: str,
    current_user: User = Depends(require_role(["hr", "admin"])),
    controller: HRController = Depends(_get_hr_controller),
):
    """Get employee profile and appraisal history."""
    return await controller.get_employee_detail(employee_id, current_user)


@router.delete("/employees/{employee_id}")
async def remove_employee(
    employee_id: str,
    current_user: User = Depends(require_role(["hr", "admin"])),
    controller: HRController = Depends(_get_hr_controller),
):
    """Remove an employee from the company."""
    return await controller.remove_employee(employee_id, current_user)


@router.post("/cycles", response_model=CycleResponse)
async def create_cycle(
    request: CreateCycleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(["hr", "admin"])),
):
    """Create a new appraisal cycle."""
    controller = CycleController(db)
    return await controller.create_cycle(request, current_user)


@router.get("/cycles", response_model=CycleListResponse)
async def list_cycles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(["hr", "admin"])),
):
    """List appraisal cycles for the company."""
    controller = CycleController(db)
    return await controller.list_cycles(current_user)


@router.post("/cycles/{cycle_id}/participants", response_model=ParticipantListResponse)
async def add_participants(
    cycle_id: str,
    request: AddParticipantsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(["hr", "admin"])),
):
    """Add employees to an appraisal cycle."""
    controller = CycleController(db)
    return await controller.add_participants(cycle_id, request, current_user)


@router.post("/cycles/{cycle_id}/start")
async def start_cycle(
    cycle_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(["hr", "admin"])),
):
    """Start a draft appraisal cycle."""
    controller = CycleController(db)
    return await controller.start_cycle(cycle_id, current_user)


@router.get("/cycles/{cycle_id}/participants", response_model=ParticipantListResponse)
async def list_participants(
    cycle_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(["hr", "admin"])),
):
    """List participants in a cycle."""
    controller = CycleController(db)
    return await controller.list_participants(cycle_id, current_user)


@router.post("/participants/{participant_id}/proceed")
async def proceed_participant(
    participant_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(["hr", "admin"])),
):
    """Advance participant to lead review after HR approval."""
    controller = CycleController(db)
    return await controller.proceed(participant_id, current_user)


@router.post("/participants/{participant_id}/schedule-meeting")
async def schedule_meeting(
    participant_id: str,
    request: ScheduleMeetingRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(["hr", "admin"])),
):
    """Schedule an IDP meeting for a participant."""
    controller = CycleController(db)
    return await controller.schedule_meeting(participant_id, request, current_user)
