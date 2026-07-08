import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password, generate_random_password
from app.models.company import Company
from app.models.user import User


async def create_company_with_admin(
    db: AsyncSession, company_name: str, username: str, password: str
) -> tuple[Company, User]:
    company = Company(name=company_name)
    db.add(company)
    await db.flush()

    admin_user = User(
        company_id=company.id,
        username=username,
        password_hash=hash_password(password),
        role="admin",
    )
    db.add(admin_user)
    await db.commit()
    await db.refresh(company)
    await db.refresh(admin_user)
    return company, admin_user


async def authenticate_user(
    db: AsyncSession, company_name: str, username: str, password: str
) -> User | None:
    result = await db.execute(
        select(User)
        .join(Company)
        .where(Company.name == company_name, User.username == username)
    )
    user = result.scalar_one_or_none()

    if user is None or not verify_password(password, user.password_hash):
        return None
    return user


async def create_hr_user(
    db: AsyncSession, company_id: uuid.UUID, username: str
) -> tuple[User, str]:
    plain_password = generate_random_password()
    hr_user = User(
        company_id=company_id,
        username=username,
        password_hash=hash_password(plain_password),
        role="hr",
    )
    db.add(hr_user)
    await db.commit()
    await db.refresh(hr_user)
    return hr_user, plain_password


async def get_company_by_name(db: AsyncSession, name: str) -> Company | None:
    result = await db.execute(select(Company).where(Company.name == name))
    return result.scalar_one_or_none()
