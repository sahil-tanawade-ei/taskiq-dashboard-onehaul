from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_user_repository import (
    TenantEntityUserRepository,
)
from app.services.tenant.schemas.create_tenant_entity_user import (
    CreateTenantEntityUserRequest,
    CreateTenantEntityUserResponse,
)
from app.services.tenant.schemas.tenant_entity_user import TenantEntityUserCreate


class CreateTenantEntityUser(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantEntityUserRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_user_repo = TenantEntityUserRepository(db_session=db_session)

    async def execute(self) -> CreateTenantEntityUserResponse:
        dto = TenantEntityUserCreate.model_validate(self.request_dto.to_dict())

        tenant_entity_user = await self.tenant_entity_user_repo.create_tenant_entity_user(dto)

        if tenant_entity_user is None:
            raise AppValidationError("Tenant entity user could not be created. Please check the input data.")

        return CreateTenantEntityUserResponse.model_validate(tenant_entity_user)
