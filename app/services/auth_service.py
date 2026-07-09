from app.core.logging import logger
from app.core.security import hash_password, verify_password, create_access_token
from app.repositories.company_repository import CompanyRepository
from app.repositories.user_repository import UserRepository


class AuthService:
    """Authentication and company registration logic."""

    def __init__(
        self,
        company_repo: CompanyRepository,
        user_repo: UserRepository,
    ):
        self.company_repo = company_repo
        self.user_repo = user_repo

    async def register_company(
        self, company_name: str, username: str, password: str
    ) -> dict:
        """Register a company and create its admin user."""
        existing = await self.company_repo.find_by_name(company_name)
        if existing:
            logger.warning("Registration attempt for existing company: %s", company_name)
            raise ValueError("Company name already registered")

        company = await self.company_repo.create(company_name)
        admin_user = await self.user_repo.create(
            company_id=company.id,
            username=username,
            password_hash=hash_password(password),
            role="admin",
        )
        await self.user_repo.commit()

        token = create_access_token(data={"sub": str(admin_user.id), "role": admin_user.role})
        logger.info("Company registered: %s (admin: %s)", company_name, username)

        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": str(admin_user.id),
            "role": admin_user.role,
            "username": admin_user.username,
            "company_name": company.name,
        }

    async def login(
        self, company_name: str, username: str, password: str
    ) -> dict:
        """Authenticate by company + username or employee ID."""
        user = await self.user_repo.find_by_company_name_and_username_or_employee_id(
            company_name, username
        )

        if user is None or not verify_password(password, user.password_hash):
            logger.warning("Failed login attempt: %s@%s", username, company_name)
            raise ValueError("Invalid credentials")

        company = await self.company_repo.find_by_name(company_name)
        token = create_access_token(data={"sub": str(user.id), "role": user.role})
        logger.info(
            "User logged in: %s (%s)@%s (role: %s)",
            user.username,
            user.employee_id,
            company_name,
            user.role,
        )

        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": str(user.id),
            "role": user.role,
            "username": user.username,
            "company_name": company.name,
        }
