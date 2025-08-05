from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand

from app.services.tenant.schemas.update_tenant_user_functional_mapping import UpdateTenantUserFunctionalMappingRequest, \
    UpdateTenantUserFunctionalMappingResponse

from app.services.tenant.repositories.tenant_user_functional_mapping_repository import \
    TenantUserFunctionalMappingRepository
from app.services.tenant.schemas.tenant_user_functional_mapping import TenantUserFunctionalMappingRead, \
    TenantUserFunctionalMappingUpdate


class UpdateTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantUserFunctionalMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_user_repo = TenantUserFunctionalMappingRepository(self.db_session)

    async def execute(self) -> UpdateTenantUserFunctionalMappingResponse:
        data = TenantUserFunctionalMappingUpdate(**self.request_dto.to_dict())
        response = await self.tenant_entity_user_repo.update_tenant_user_functional_mapping(
            data=data
        )

        return UpdateTenantUserFunctionalMappingResponse.model_validate(response)
