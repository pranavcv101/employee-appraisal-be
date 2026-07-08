import uuid

from app.core.logging import logger
from app.core.security import hash_password, generate_random_password
from app.repositories.user_repository import UserRepository


class AdminService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def add_hr(self, company_id: uuid.UUID, username: str) -> dict:
        existing = await self.user_repo.find_by_company_and_username(company_id, username)
        if existing:
            raise ValueError("Username already exists in this company")

        plain_password = generate_random_password()
        hr_user = await self.user_repo.create(
            company_id=company_id,
            username=username,
            password_hash=hash_password(plain_password),
            role="hr",
        )
        await self.user_repo.commit()

        logger.info("HR user created: %s (company: %s)", username, company_id)
        return {
            "id": str(hr_user.id),
            "username": hr_user.username,
            "generated_password": plain_password,
            "message": "Share this password with the HR. It will not be shown again.",
        }

    async def list_hrs(self, company_id: uuid.UUID) -> list[dict]:
        hr_users = await self.user_repo.find_all_by_company_and_role(company_id, "hr")
        return [
            {
                "id": str(u.id),
                "username": u.username,
                "created_at": u.created_at.isoformat(),
            }
            for u in hr_users
        ]

    async def remove_hr(self, company_id: uuid.UUID, hr_id: uuid.UUID) -> None:
        user = await self.user_repo.find_by_id(hr_id)
        if user is None:
            raise ValueError("HR user not found")
        if user.company_id != company_id:
            raise PermissionError("Cannot remove HR from another company")
        if user.role != "hr":
            raise ValueError("User is not an HR")

        await self.user_repo.delete_by_id(hr_id)
        await self.user_repo.commit()
        logger.info("HR user removed: %s (company: %s)", user.username, company_id)
