from app.extensions.base_repository import BaseRepository
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.schemas.sea_fcl_freight_rate import (
    SeaFclFreightRateCreate,
    SeaFclFreightRateRead,
)


class SeaFclFreightRateRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=SeaFclFreightRate)

    async def create_sea_fcl_freight(self, dto: SeaFclFreightRateCreate) -> SeaFclFreightRateRead:
        try:
            sea_fcl_freight_rate = SeaFclFreightRate(**dto.to_dict())
            sea_fcl_freight_rate = await self.add_and_flush(sea_fcl_freight_rate)
            return SeaFclFreightRateRead.model_validate(sea_fcl_freight_rate)
        except Exception as e:
            raise e
