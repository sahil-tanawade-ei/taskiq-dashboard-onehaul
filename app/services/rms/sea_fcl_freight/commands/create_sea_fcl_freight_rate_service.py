from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_service_repository import (
    SeaFclFreightRateServiceRepository,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_service import (
    CreateSeaFclFreightRateServiceRequest,
    CreateSeaFclFreightRatesServiceResponse,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceCreate,
)


class CreateSeaFclFreightRateService(AsyncBaseCommand):
    def __init__(self, request_dto: CreateSeaFclFreightRateServiceRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_service_repo = SeaFclFreightRateServiceRepository(db_session=db_session)

    async def execute(self) -> CreateSeaFclFreightRatesServiceResponse:
        create_dto = SeaFclFreightRateServiceCreate.model_validate(self.request_dto)

        sea_fcl_freight_rate_service = await self.sea_fcl_freight_rate_service_repo.create_fcl_freight_rate_service(
            dto=create_dto
        )

        return CreateSeaFclFreightRatesServiceResponse.model_validate(sea_fcl_freight_rate_service)
