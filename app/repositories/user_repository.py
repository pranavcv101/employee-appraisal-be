import uuid

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.company import Company


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def find_by_company_and_username(
        self, company_id: uuid.UUID, username: str
    ) -> User | None:
        result = await self.db.execute(
            select(User).where(
                User.company_id == company_id,
                User.username == username,
            )
        )
        return result.scalar_one_or_none()

    async def find_by_company_name_and_username(
        self, company_name: str, username: str
    ) -> User | None:
        result = await self.db.execute(
            select(User)
            .join(Company)
            .where(Company.name == company_name, User.username == username)
        )
        return result.scalar_one_or_none()

    async def find_all_by_company_and_role(
        self, company_id: uuid.UUID, role: str
    ) -> list[User]:
        result = await self.db.execute(
            select(User).where(
                User.company_id == company_id,
                User.role == role,
            )
        )
        return list(result.scalars().all())

    async def create(
        self,
        company_id: uuid.UUID,
        username: str,
        password_hash: str,
        role: str,
    ) -> User:
        user = User(
            company_id=company_id,
            username=username,
            password_hash=password_hash,
            role=role,
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def delete_by_id(self, user_id: uuid.UUID) -> bool:
        result = await self.db.execute(delete(User).where(User.id == user_id))
        return result.rowcount > 0

    async def commit(self) -> None:
        await self.db.commit()
