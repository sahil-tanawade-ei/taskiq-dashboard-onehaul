from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import \
    TenantUserFunctionalMappingRepository
from app.services.tenant.schemas.get_tenant_user_functional_mapping import GetTenantUserFunctionalMappingRequest, \
    GetTenantUserFunctionalMappingResponse, TenantUserFunctionalMappingResponse


class GetTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantUserFunctionalMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_user_repo = TenantUserFunctionalMappingRepository(db_session=db_session)

    async def execute(self) -> list[GetTenantUserFunctionalMappingResponse]:
        response = await self.tenant_entity_user_repo.get_tenant_user_functional_mapping_tenant_user_id(
            tenant_user_id=self.request_dto.tenant_user_id)
        return [
            GetTenantUserFunctionalMappingResponse(
                mappings=[TenantUserFunctionalMappingResponse.model_validate(r)]
            )
            for r in response
        ]
