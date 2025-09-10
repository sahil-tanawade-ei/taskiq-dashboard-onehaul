from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_service import (
    SeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceCreate,
    SeaFclFreightRateServiceRead,
    SeaFclFreightRateServiceUpdate,
)


class SeaFclFreightRateServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SeaFclFreightRateService)

    async def create_fcl_freight_rate_service(
            self, dto: SeaFclFreightRateServiceCreate
    ) -> SeaFclFreightRateServiceRead:
        try:
            sea_fcl_freight_rate_service = SeaFclFreightRateService(**dto.to_dict())
            await self.add_and_flush(sea_fcl_freight_rate_service)
            return SeaFclFreightRateServiceRead.model_validate(sea_fcl_freight_rate_service)
        except Exception as e:
            raise e

    async def update_fcl_freight_rate_service(
            self, update_dto: SeaFclFreightRateServiceUpdate
    ) -> SeaFclFreightRateServiceRead:
        sea_fcl_freight_rate_service = await self.find_by("id", update_dto.id)

        if not sea_fcl_freight_rate_service:
            raise AppValidationError("SeaFclFreightRateService not found with the given ID")

        update_data = update_dto.to_dict(exclude_unset=True)

        for key, value in update_data.items():
            setattr(sea_fcl_freight_rate_service, key, value)

        await self.update_and_flush(sea_fcl_freight_rate_service)

        return SeaFclFreightRateServiceRead.model_validate(sea_fcl_freight_rate_service)
