from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersion,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersionCreate,
    SeaFclFreightRateVersionRead,
    SeaFclFreightRateVersionUpdate,
)


class SeaFclFreightRateVersionRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SeaFclFreightRateVersion)

    async def create_fcl_freight_rate_version(
            self, create_dto: SeaFclFreightRateVersionCreate
    ) -> SeaFclFreightRateVersionRead:
        try:
            sea_fcl_freight_rate_version = SeaFclFreightRateVersion(**create_dto.to_dict(mode='python'))
            await self.add_and_flush(sea_fcl_freight_rate_version)
            return SeaFclFreightRateVersionRead.model_validate(sea_fcl_freight_rate_version)
        except Exception as e:
            raise e

    async def update_fcl_freight_rate_version(
            self, update_dto: SeaFclFreightRateVersionUpdate
    ) -> SeaFclFreightRateVersionRead:
        try:
            fcl_freight_rate_version = await self.find_by('id', update_dto.id)

            if not fcl_freight_rate_version:
                raise AppValidationError("SeaFclFreightRateVersion not found with the given ID")

            for key, value in update_dto.to_dict(mode='python', exclude_unset=True).items():
                setattr(fcl_freight_rate_version, key, value)

            await self.update_and_flush(fcl_freight_rate_version)
            return SeaFclFreightRateVersionRead.model_validate(fcl_freight_rate_version)
        except Exception as e:
            raise e

    async def update_validities(
            self, rate_version_id: int, new_valid_from: datetime, new_valid_to: datetime
    ) -> SeaFclFreightRateVersionRead:
        try:
            fcl_freight_rate_version = await self.find_by('id', rate_version_id)

            if not fcl_freight_rate_version:
                raise AppValidationError("SeaFclFreightRateVersion not found with the given ID")

            fcl_freight_rate_version.validity_start_date = new_valid_from
            fcl_freight_rate_version.validity_end_date = new_valid_to

            await self.update_and_flush(fcl_freight_rate_version)
            return SeaFclFreightRateVersionRead.model_validate(fcl_freight_rate_version)
        except Exception as e:
            raise e
