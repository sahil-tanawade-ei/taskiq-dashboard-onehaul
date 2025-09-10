from app.constants.enums.rms_enums import SeaFclFreightRateChargeState
from app.extensions.base_repository import BaseRepository
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_charge import (
    SeaFclFreightRateCharge,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_charge import (
    SeaFclFreightRateChargeCreate,
    SeaFclFreightRateChargeRead,
)


class SeaFclFreightRateChargeRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=SeaFclFreightRateCharge)

    async def create(
            self, create_dto: SeaFclFreightRateChargeCreate
    ) -> SeaFclFreightRateChargeRead:
        charge = await self.find_or_initialized_by({
            "sea_fcl_freight_rate_id": create_dto.sea_fcl_freight_rate_id,
            "sea_fcl_freight_rate_service_id": create_dto.sea_fcl_freight_rate_service_id,
            "charge_code_id": create_dto.charge_code_id
        })

        exclude_keys = {"sea_fcl_freight_rate_id", "sea_fcl_freight_rate_service_id", "charge_code_id"}
        update_data = create_dto.to_dict(exclude=exclude_keys)

        for key, value in update_data.items():
            setattr(charge, key, value)

        await self.add_and_flush(charge)

        return SeaFclFreightRateChargeRead.model_validate(charge)

    async def mark_as_inactive(self, charge: SeaFclFreightRateCharge) -> SeaFclFreightRateChargeRead:
        charge.state = SeaFclFreightRateChargeState.INACTIVE.value
        await self.update_and_flush(charge)

        return SeaFclFreightRateChargeRead.model_validate(charge)
