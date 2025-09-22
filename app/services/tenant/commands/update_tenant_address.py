from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_address_repository import TenantAddressRepository
from app.services.tenant.schemas.tenant_address_schema import TenantAddressUpdate
from app.services.tenant.schemas.update_tenant_address_schema import (
    UpdateTenantAddressRequest,
    UpdateTenantAddressResponse,
)


class UpdateTenantAddress(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantAddressRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_address_repo = TenantAddressRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantAddressResponse:
        update_dto = TenantAddressUpdate.model_validate(self.request_dto)
        tenant_address = await self.tenant_address_repo.update_address(update_dto=update_dto)
        return UpdateTenantAddressResponse.model_validate(tenant_address)
