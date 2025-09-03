from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_charge_repository import (
    SeaFclFreightRateChargeRepository,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_service_repository import (
    SeaFclFreightRateServiceRepository,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_charge import (
    CreateFclFreightRateChargeResponse,
    CreateSeaFclFreightRateChargeRequest,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_charge import (
    SeaFclFreightRateChargeCreate,
)


class CreateSeaFclFreightRateCharge(AsyncBaseCommand):
    def __init__(self, request_dto: CreateSeaFclFreightRateChargeRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_charge_repo = SeaFclFreightRateChargeRepository(db_session=db_session)
        self.tenant_charge_code_repo = TenantChargeCodeRepository(db_session=db_session)
        self.sea_fcl_freight_service_repo = SeaFclFreightRateServiceRepository(db_session=db_session)

    async def execute(self) -> CreateFclFreightRateChargeResponse:
        sea_fcl_freight_rate_service = await self.sea_fcl_freight_service_repo.find_by(
            'id', self.request_dto.sea_fcl_freight_rate_service_id
        )

        if not sea_fcl_freight_rate_service:
            raise AppValidationError(
                details={"sea_fcl_freight_rate_service_id": "invalid sea fcl freight rate service id"}
            )

        tenant_charge_code = await self.tenant_charge_code_repo.find_by_service_type(
            charge_code_id=self.request_dto.charge_code_id,
            service_type=sea_fcl_freight_rate_service.service_type,
        )

        if not tenant_charge_code:
            raise AppValidationError(
                details={
                    "charge_code_id": f"invalid charge code id for service type {sea_fcl_freight_rate_service.service_type}"
                }
            )

        create_dto = SeaFclFreightRateChargeCreate.model_validate(
            {
                **self.request_dto.to_dict(mode='python'),
                'charge_code': tenant_charge_code.code
            }
        )

        freight_rate_charge = await self.rate_charge_repo.create(create_dto=create_dto)

        return CreateFclFreightRateChargeResponse.model_validate(freight_rate_charge)
