import uuid

from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.company import Company


class UserRepository:
    """Database access for users."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_by_id(self, user_id: uuid.UUID) -> User | None:
        """Return a user by primary key."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def find_by_employee_id(self, company_id: uuid.UUID, employee_id: str) -> User | None:
        """Return a user by company-scoped employee ID (e.g. E-001)."""
        result = await self.db.execute(
            select(User).where(
                User.company_id == company_id,
                User.employee_id == employee_id,
            )
        )
        return result.scalar_one_or_none()

    async def find_by_company_and_username(
        self, company_id: uuid.UUID, username: str
    ) -> User | None:
        """Return a user by username within a company."""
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
        """Return a user by company name and username."""
        result = await self.db.execute(
            select(User)
            .join(Company)
            .where(Company.name == company_name, User.username == username)
        )
        return result.scalar_one_or_none()

    async def find_by_company_name_and_username_or_employee_id(
        self, company_name: str, identifier: str
    ) -> User | None:
        """Resolve login identifier as username first, then employee ID (case-insensitive)."""
        user = await self.find_by_company_name_and_username(company_name, identifier)
        if user:
            return user

        normalized = identifier.strip().upper()
        result = await self.db.execute(
            select(User)
            .join(Company)
            .where(
                Company.name == company_name,
                func.upper(User.employee_id) == normalized,
            )
        )
        return result.scalar_one_or_none()

    async def find_all_by_company_and_role(
        self, company_id: uuid.UUID, role: str
    ) -> list[User]:
        """List users in a company with a given role."""
        result = await self.db.execute(
            select(User).where(
                User.company_id == company_id,
                User.role == role,
            )
        )
        return list(result.scalars().all())

    async def find_all_by_company(self, company_id: uuid.UUID) -> list[User]:
        """List all users in a company."""
        result = await self.db.execute(
            select(User).where(User.company_id == company_id)
        )
        return list(result.scalars().all())

    async def generate_next_employee_id(self, company_id: uuid.UUID) -> str:
        """Generate the next sequential employee ID (E-001, E-002, ...)."""
        result = await self.db.execute(
            select(func.max(User.employee_id)).where(User.company_id == company_id)
        )
        max_id = result.scalar_one_or_none()
        if max_id and max_id.startswith("E-"):
            try:
                num = int(max_id.split("-")[1]) + 1
            except (ValueError, IndexError):
                num = 1
        else:
            num = 1
        return f"E-{num:03d}"

    async def create(
        self,
        company_id: uuid.UUID,
        username: str,
        password_hash: str,
        role: str,
        employee_id: str | None = None,
        full_name: str = "",
        designation: str = "",
        date_of_joining=None,
        skillset: str | None = None,
    ) -> User:
        """Create a user; auto-generates employee_id if not provided."""
        if not employee_id:
            employee_id = await self.generate_next_employee_id(company_id)
        user = User(
            company_id=company_id,
            username=username,
            password_hash=password_hash,
            role=role,
            employee_id=employee_id,
            full_name=full_name,
            designation=designation,
            date_of_joining=date_of_joining,
            skillset=skillset,
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def delete_by_id(self, user_id: uuid.UUID) -> bool:
        """Delete a user. Returns True if a row was removed."""
        result = await self.db.execute(delete(User).where(User.id == user_id))
        return result.rowcount > 0

    async def commit(self) -> None:
        """Commit the current transaction."""
        await self.db.commit()
