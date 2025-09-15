from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.schemas.get_tenant_user_functional_mapping import (
    GetTenantUserFunctionalMappingRequest,
    GetTenantUserFunctionalMappingResponse,
)


class GetTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantUserFunctionalMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=db_session)

    async def execute(self) -> GetTenantUserFunctionalMappingResponse:
        functional_mappings = await self.functional_mapping_repo.fetch_by_tenant_user_id(
            self.request_dto
        )
        breakpoint()
        return GetTenantUserFunctionalMappingResponse(
            data=functional_mappings
        )
