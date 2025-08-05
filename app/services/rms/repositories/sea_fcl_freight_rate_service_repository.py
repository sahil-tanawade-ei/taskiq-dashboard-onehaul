from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.rms.models.sea_fcl_freight_rate_service import SeaFclFreightRateService
from app.services.rms.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceCreate,
    SeaFclFreightRateServiceRead,
)


class SeaFclFreightRateServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model='SeaFclFreightRateService')

    async def create_fcl_freight_rate_service(self, dto: SeaFclFreightRateServiceCreate) -> SeaFclFreightRateServiceRead:
        try:
            sea_fcl_freight_rate_service = SeaFclFreightRateService(**dto.to_dict())
            await self.add_and_flush(sea_fcl_freight_rate_service)
            return SeaFclFreightRateServiceRead.model_validate(sea_fcl_freight_rate_service)
        except Exception as e:
            raise e
