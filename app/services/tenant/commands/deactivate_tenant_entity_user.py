from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_user_repository import (
    TenantEntityUserRepository,
)
from app.services.tenant.schemas.deactivate_tenant_entity_user import (
    DeactivateTenantEntityUserRequest,
    DeactivateTenantEntityUserResponse,
)


class DeactivateTenantEntityUser(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateTenantEntityUserRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_user_repo = TenantEntityUserRepository(self.db_session)

    async def execute(self) -> DeactivateTenantEntityUserResponse:
        response = await self.tenant_entity_user_repo.deactivate_tenant_entity_user(
            tenant_entity_user_id=self.request_dto.id
        )

        return DeactivateTenantEntityUserResponse.model_validate(response)
