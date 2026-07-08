import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company


class CompanyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_by_name(self, name: str) -> Company | None:
        result = await self.db.execute(select(Company).where(Company.name == name))
        return result.scalar_one_or_none()

    async def find_by_id(self, company_id: uuid.UUID) -> Company | None:
        result = await self.db.execute(select(Company).where(Company.id == company_id))
        return result.scalar_one_or_none()

    async def create(self, name: str) -> Company:
        company = Company(name=name)
        self.db.add(company)
        await self.db.flush()
        await self.db.refresh(company)
        return company
