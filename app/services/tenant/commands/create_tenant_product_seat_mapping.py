from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_product_seat_mapping_repository import (
    TenantProductSeatMappingRepository,
)
from app.services.tenant.schemas.create_tenant_product_seat_mapping_schema import (
    CreateTenantProductSeatMappingRequest,
    CreateTenantProductSeatMappingResponse,
)
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingCreate,
)


class CreateTenantProductSeatMapping(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantProductSeatMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)

    async def execute(self) -> CreateTenantProductSeatMappingResponse:
        create_dto = TenantProductSeatMappingCreate.model_validate(self.request_dto)
        tenant_product_seat_mapping = await self.tenant_product_seat_mapping_repo.create_mapping(create_dto=create_dto)
        return CreateTenantProductSeatMappingResponse.model_validate(tenant_product_seat_mapping)
