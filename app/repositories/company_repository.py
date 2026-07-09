import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company


class CompanyRepository:
    """Database access for companies."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_by_name(self, name: str) -> Company | None:
        """Return a company by name."""
        result = await self.db.execute(select(Company).where(Company.name == name))
        return result.scalar_one_or_none()

    async def find_by_id(self, company_id: uuid.UUID) -> Company | None:
        """Return a company by primary key."""
        result = await self.db.execute(select(Company).where(Company.id == company_id))
        return result.scalar_one_or_none()

    async def create(self, name: str) -> Company:
        """Create a new company."""
        company = Company(name=name)
        self.db.add(company)
        await self.db.flush()
        await self.db.refresh(company)
        return company
