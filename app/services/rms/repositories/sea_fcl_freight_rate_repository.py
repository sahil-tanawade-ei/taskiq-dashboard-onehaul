from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.schemas.sea_fcl_freight_rate import (
    SeaFclFreightRateCreate,
    SeaFclFreightRateRead,
    SeaFclFreightRateUpdate,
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

    async def update_current_version_id(self, sea_fcl_freight_rate_id: int, version_id: int) -> SeaFclFreightRateRead:
        sea_fcl_freight_rate = await self.find_by('id', sea_fcl_freight_rate_id)

        if not sea_fcl_freight_rate:
            raise AppValidationError(f"Sea FCL Freight Rate with id {sea_fcl_freight_rate_id} does not exist.")

        sea_fcl_freight_rate.current_version_id = version_id
        updated_sea_fcl_freight_rate = await self.add_and_flush(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)

    async def update_sea_fcl_freight_rate(
            self, sea_fcl_freight_rate_id: int, update_dto: SeaFclFreightRateUpdate
    ) -> SeaFclFreightRateRead:
        sea_fcl_freight_rate = await self.find_by('id', sea_fcl_freight_rate_id)

        if not sea_fcl_freight_rate:
            raise AppValidationError(f"Sea FCL Freight Rate with id {sea_fcl_freight_rate_id} does not exist.")

        for key, value in update_dto.to_dict(exclude_unset=True).items():
            setattr(sea_fcl_freight_rate, key, value)

        updated_sea_fcl_freight_rate = await self.add_and_flush(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)
