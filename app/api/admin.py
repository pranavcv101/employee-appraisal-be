from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.deps import require_admin
from app.models.user import User
from app.schemas.auth import AddHRRequest, AddHRResponse
from app.services.user_service import create_hr_user

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/add-hr", response_model=AddHRResponse, status_code=status.HTTP_201_CREATED)
async def add_hr(
    request: AddHRRequest,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(
        select(User).where(
            User.company_id == admin.company_id,
            User.username == request.username,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists in this company",
        )

    hr_user, plain_password = await create_hr_user(db, admin.company_id, request.username)

    return AddHRResponse(
        username=hr_user.username,
        generated_password=plain_password,
    )
