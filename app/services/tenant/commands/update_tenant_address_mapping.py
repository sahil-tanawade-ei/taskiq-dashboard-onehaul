from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_address_mapping_repository import (
    TenantAddressMappingRepository,
)
from app.services.tenant.schemas.tenant_address_mapping_schema import TenantAddressMappingUpdate
from app.services.tenant.schemas.update_tenant_address_mapping_schema import (
    UpdateTenantAddressMappingRequest,
    UpdateTenantAddressMappingResponse,
)


class UpdateTenantAddressMapping(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantAddressMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_address_mapping_repo = TenantAddressMappingRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantAddressMappingResponse:
        update_dto = TenantAddressMappingUpdate.model_validate(self.request_dto)
        tenant_address_mapping = await self.tenant_address_mapping_repo.update_mapping(update_dto=update_dto)
        return UpdateTenantAddressMappingResponse.model_validate(tenant_address_mapping)
