from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.deactivate_tenant_user import DeactivateTenantUserRequestDto
from app.core.error_handler import AppNotFoundError, AppBusinessLogicError


class DeactivateTenantUser(BaseCommand):
    def __init__(self, request_dto: DeactivateTenantUserRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.tenant_user = None

    async def validate_request(self):
        self.tenant_user = await self.tenant_user_repo.find_by_id(self.request_dto.tenant_user_id)

        if not self.tenant_user:
            raise AppNotFoundError("Tenant user not found")

        if self.tenant_user.state == "inactive":
            raise AppBusinessLogicError("Tenant user is already inactive")

    async def execute(self):
        await super().execute()

        if self.tenant_user is None:
            raise AppNotFoundError("Tenant user not found")

        await self.tenant_user_repo.mark_tenant_user_as_inactive(self.tenant_user)

        return {
            "tenant_user_id": self.tenant_user.id
        }
