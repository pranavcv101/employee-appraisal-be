import uuid
from datetime import date

from app.core.logging import logger
from app.core.security import hash_password, generate_random_password
from app.repositories.user_repository import UserRepository


class AdminService:
    """Admin and HR user management for a company."""

    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def add_hr(
        self,
        company_id: uuid.UUID,
        username: str,
        full_name: str = "",
        designation: str = "",
        date_of_joining: date | None = None,
    ) -> dict:
        """Create an HR user with a one-time generated password."""
        existing = await self.user_repo.find_by_company_and_username(company_id, username)
        if existing:
            raise ValueError("Username already exists in this company")

        plain_password = generate_random_password()
        hr_user = await self.user_repo.create(
            company_id=company_id,
            username=username,
            password_hash=hash_password(plain_password),
            role="hr",
            full_name=full_name,
            designation=designation,
            date_of_joining=date_of_joining,
        )
        await self.user_repo.commit()

        logger.info("HR user created: %s (company: %s)", username, company_id)
        return {
            "id": str(hr_user.id),
            "username": hr_user.username,
            "employee_id": hr_user.employee_id,
            "generated_password": plain_password,
            "message": "Share this password with the HR. It will not be shown again.",
        }

    async def add_employee(
        self,
        company_id: uuid.UUID,
        username: str,
        full_name: str,
        designation: str,
        date_of_joining: date | None = None,
        skillset: str | None = None,
    ) -> dict:
        """Create an employee with a one-time generated password."""
        existing = await self.user_repo.find_by_company_and_username(company_id, username)
        if existing:
            raise ValueError("Username already exists in this company")

        plain_password = generate_random_password()
        employee = await self.user_repo.create(
            company_id=company_id,
            username=username,
            password_hash=hash_password(plain_password),
            role="employee",
            full_name=full_name,
            designation=designation,
            date_of_joining=date_of_joining,
            skillset=skillset,
        )
        await self.user_repo.commit()

        logger.info("Employee created: %s (company: %s)", username, company_id)
        return {
            "id": str(employee.id),
            "username": employee.username,
            "employee_id": employee.employee_id,
            "generated_password": plain_password,
            "message": "Share this password with the employee. It will not be shown again.",
        }

    async def list_hrs(self, company_id: uuid.UUID) -> list[dict]:
        """List HR users in a company."""
        hr_users = await self.user_repo.find_all_by_company_and_role(company_id, "hr")
        return [
            {
                "id": str(u.id),
                "username": u.username,
                "employee_id": u.employee_id,
                "full_name": u.full_name,
                "created_at": u.created_at.isoformat(),
            }
            for u in hr_users
        ]

    async def list_employees(self, company_id: uuid.UUID) -> list[dict]:
        """List all users in a company."""
        all_users = await self.user_repo.find_all_by_company(company_id)
        return [
            {
                "id": str(u.id),
                "username": u.username,
                "employee_id": u.employee_id,
                "full_name": u.full_name,
                "designation": u.designation,
                "role": u.role,
                "created_at": u.created_at.isoformat(),
            }
            for u in all_users
        ]

    async def get_employee_detail(self, company_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        """Return profile fields for a user in the company."""
        user = await self.user_repo.find_by_id(user_id)
        if user is None or user.company_id != company_id:
            raise ValueError("Employee not found")
        return {
            "id": str(user.id),
            "username": user.username,
            "employee_id": user.employee_id,
            "full_name": user.full_name,
            "designation": user.designation,
            "role": user.role,
            "date_of_joining": user.date_of_joining.isoformat() if user.date_of_joining else None,
            "skillset": user.skillset,
            "created_at": user.created_at.isoformat(),
        }

    async def remove_employee(self, company_id: uuid.UUID, user_id: uuid.UUID) -> None:
        """Remove a user; admin accounts cannot be deleted."""
        user = await self.user_repo.find_by_id(user_id)
        if user is None:
            raise ValueError("Employee not found")
        if user.company_id != company_id:
            raise PermissionError("Cannot remove employee from another company")
        if user.role == "admin":
            raise PermissionError("Cannot remove admin user")

        await self.user_repo.delete_by_id(user_id)
        await self.user_repo.commit()
        logger.info("Employee removed: %s (company: %s)", user.username, company_id)

    async def remove_hr(self, company_id: uuid.UUID, hr_id: uuid.UUID) -> None:
        """Remove an HR user from the company."""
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
