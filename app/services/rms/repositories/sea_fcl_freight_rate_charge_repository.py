from app.extensions.base_repository import BaseRepository
from app.services.rms.models.sea_fcl_freight_rate_charge import SeaFclFreightRateCharge
from app.services.rms.schemas.sea_fcl_freight_rate_charge import SeaFclFreightRateChargeCreate, \
    SeaFclFreightRateChargeRead


class SeaFclFreightRateChargeRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=SeaFclFreightRateCharge)

    async def create(self, create_dto: SeaFclFreightRateChargeCreate) -> SeaFclFreightRateChargeRead:
        try:
            sea_fcl_freight_rate_charge = SeaFclFreightRateCharge(**create_dto.to_dict())
            await self.add_and_flush(sea_fcl_freight_rate_charge)
            return SeaFclFreightRateChargeRead.model_validate(sea_fcl_freight_rate_charge)
        except Exception as e:
            raise e
