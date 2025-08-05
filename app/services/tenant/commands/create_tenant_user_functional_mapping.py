from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.schemas.create_tenant_user_functional_mapping import (
    CreateTenantUserFunctionalMappingRequest,
    CreateTenantUserFunctionalMappingResponse,
)
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingCreate,
)


class CreateTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantUserFunctionalMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_user_repo = TenantUserFunctionalMappingRepository(db_session=db_session)

    async def execute(self) -> CreateTenantUserFunctionalMappingResponse:
        dto = TenantUserFunctionalMappingCreate.model_validate(self.request_dto.to_dict())
        tenant_entity_user = await self.tenant_entity_user_repo.create_tenant_user_functional_mapping(dto)
        if tenant_entity_user is None:
            raise AppValidationError("Tenant entity user could not be created. Please check the input data.")

        return CreateTenantUserFunctionalMappingResponse.model_validate(tenant_entity_user)
