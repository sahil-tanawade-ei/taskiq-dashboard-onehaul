from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.deactivate_sea_fcl_freight_rates import (
    DeactivateSeaFclFreightRatesRequest,
    DeactivateSeaFclFreightRatesResponse,
)


class DeactivateSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateSeaFclFreightRatesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> DeactivateSeaFclFreightRatesResponse:
        query = select(SeaFclFreightRate).where(
            SeaFclFreightRate.id.in_(self.request_dto.sea_fcl_freight_rate_ids)
        )

        result = await self.db_session.execute(query)
        sea_fcl_freight_rates = result.scalars().all()

        for fcl_freight_rate in sea_fcl_freight_rates:
            await self.fcl_freight_rate_repo.mark_as_inactive(fcl_freight_rate)

        return DeactivateSeaFclFreightRatesResponse.model_validate(self.request_dto)
