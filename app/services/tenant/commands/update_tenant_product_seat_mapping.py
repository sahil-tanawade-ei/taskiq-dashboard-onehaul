from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_product_seat_mapping_repository import (
    TenantProductSeatMappingRepository,
)
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingUpdate,
)
from app.services.tenant.schemas.update_tenant_product_seat_mapping_schema import (
    UpdateTenantProductSeatMappingRequest,
    UpdateTenantProductSeatMappingResponse,
)


class UpdateTenantProductSeatMapping(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantProductSeatMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantProductSeatMappingResponse:
        update_dto = TenantProductSeatMappingUpdate.model_validate(self.request_dto)
        tenant_product_seat_mapping = await self.tenant_product_seat_mapping_repo.update_mapping(update_dto=update_dto)
        return UpdateTenantProductSeatMappingResponse.model_validate(tenant_product_seat_mapping)
