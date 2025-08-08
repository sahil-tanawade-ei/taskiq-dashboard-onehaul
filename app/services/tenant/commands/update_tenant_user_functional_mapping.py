from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingUpdate,
)
from app.services.tenant.schemas.update_tenant_user_functional_mapping import (
    UpdateTenantUserFunctionalMappingRequest,
    UpdateTenantUserFunctionalMappingResponse,
)


class UpdateTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantUserFunctionalMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_user_repo = TenantUserFunctionalMappingRepository(self.db_session)

    async def execute(self) -> UpdateTenantUserFunctionalMappingResponse:
        update_dto = TenantUserFunctionalMappingUpdate.model_validate(self.request_dto)

        functional_mapping = await (
            self.tenant_entity_user_repo.
            update_tenant_user_functional_mapping(update_dto=update_dto)
        )

        return UpdateTenantUserFunctionalMappingResponse.model_validate(functional_mapping)
