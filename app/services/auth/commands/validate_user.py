from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppNotFoundError, AppValidationError
from app.extensions.base_command import BaseCommand
from app.services.auth.schemas.validate_user import ValidateUserRequest
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.users.repositories.user_repository import UserRepository


class ValidateUser(BaseCommand):
    def __init__(self, request: ValidateUserRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        if self.request.email is not None:
            user = await self.user_repo.find_by('email', self.request.email)
        else:
            raise AppValidationError(
                "Validation failed",
                details={"email": "Email must be provided"}
            )

        if not user:
            raise AppNotFoundError("User not found")

        tenant_user = await self.tenant_user_repo.find_by('user_id', user.id)

        if not tenant_user:
            raise AppNotFoundError("Tenant user not found for the given user")

        allowed_login_methods = tenant_user.allowed_login_methods

        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "allowed_login_methods": allowed_login_methods
        }
