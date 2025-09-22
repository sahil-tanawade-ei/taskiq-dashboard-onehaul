from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_address_mapping_repository import (
    TenantAddressMappingRepository,
)
from app.services.tenant.schemas.create_tenant_address_mapping_schema import (
    CreateTenantAddressMappingRequest,
    CreateTenantAddressMappingResponse,
)
from app.services.tenant.schemas.tenant_address_mapping_schema import TenantAddressMappingCreate


class CreateTenantAddressMapping(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantAddressMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_address_mapping_repo = TenantAddressMappingRepository(db_session=db_session)

    async def execute(self) -> CreateTenantAddressMappingResponse:
        create_dto = TenantAddressMappingCreate.model_validate(self.request_dto)
        tenant_address_mapping = await self.tenant_address_mapping_repo.create_mapping(create_dto=create_dto)
        return CreateTenantAddressMappingResponse.model_validate(tenant_address_mapping)
