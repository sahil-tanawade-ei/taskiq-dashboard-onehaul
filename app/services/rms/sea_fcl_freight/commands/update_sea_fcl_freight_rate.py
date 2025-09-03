from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import SeaFclFreightRateUpdate
from app.services.rms.sea_fcl_freight.schemas.update_sea_fcl_freight_rate import (
    UpdateSeaFclFreightRateRequest,
    UpdateSeaFclFreightRateResponse,
)


class UpdateSeaFclFreightRate(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateSeaFclFreightRateRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> UpdateSeaFclFreightRateResponse:
        sea_fcl_freight_rate_id = self.request_dto.id

        update_dto = SeaFclFreightRateUpdate.model_validate(self.request_dto.to_dict(exclude={"id"}))

        sea_fcl_freight_rate = await self.fcl_freight_rate_repo.update_sea_fcl_freight_rate(
            sea_fcl_freight_rate_id=sea_fcl_freight_rate_id, update_dto=update_dto
        )

        return UpdateSeaFclFreightRateResponse.model_validate(sea_fcl_freight_rate)
