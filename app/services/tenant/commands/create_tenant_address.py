from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_address_repository import TenantAddressRepository
from app.services.tenant.schemas.create_tenant_address_schema import (
    CreateTenantAddressRequest,
    CreateTenantAddressResponse,
)
from app.services.tenant.schemas.tenant_address_schema import TenantAddressCreate


class CreateTenantAddress(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantAddressRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_address_repo = TenantAddressRepository(db_session=db_session)

    async def execute(self) -> CreateTenantAddressResponse:
        create_dto = TenantAddressCreate.model_validate(self.request_dto)
        tenant_address = await self.tenant_address_repo.create_address(create_dto=create_dto)
        return CreateTenantAddressResponse.model_validate(tenant_address)
