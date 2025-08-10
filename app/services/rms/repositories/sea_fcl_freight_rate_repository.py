from sqlalchemy import Select, or_, and_

from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.schemas.list_sea_fcl_freight_rates import RequestValidityOverlap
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

    async def mark_as_active(self, sea_fcl_freight_rate: SeaFclFreightRate) -> SeaFclFreightRateRead:
        sea_fcl_freight_rate.state = SeaFclFreightRateState.ACTIVE.value
        updated_sea_fcl_freight_rate = await self.add_and_flush(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)

    @staticmethod
    def apply_validity_overlap_filter(query: Select, validity_overlap: RequestValidityOverlap) -> Select:
        version = SeaFclFreightRate.current_rate_version

        overlap_condition = and_(
            version.validity_start_date <= validity_overlap.validity_end_date,
            version.validity_end_date >= validity_overlap.validity_start_date
        )

        return query.join(version).where(overlap_condition)
