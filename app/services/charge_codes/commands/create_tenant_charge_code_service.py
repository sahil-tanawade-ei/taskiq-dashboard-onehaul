
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.repositories.tenant_charge_code_service_repository import (
    TenantChargeCodeServiceRepository,
)
from app.services.charge_codes.schemas.create_tenant_charge_code_service import (
    CreateTenantChargeCodeServiceRequest,
    CreateTenantChargeCodeServiceResponse,
)
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceCreate,
)


class CreateTenantChargeCodeService(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantChargeCodeServiceRequest, db_session: AsyncSession):
        super().__init__(db_session)

        self.request_dto = request_dto
        self.tenant_charge_code_repo = TenantChargeCodeServiceRepository(db_session=db_session)

    async def execute(self) -> CreateTenantChargeCodeServiceResponse:
        tenant_charge_code_create_dto = TenantChargeCodeServiceCreate.model_validate(
            self.request_dto
        )

        tenant_charge_code = await self.tenant_charge_code_repo.create_charge_code_service(
            dto=tenant_charge_code_create_dto
        )
        return CreateTenantChargeCodeServiceResponse.model_validate(tenant_charge_code)
