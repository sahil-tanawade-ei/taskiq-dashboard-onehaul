from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_charge_repository import (
    SeaFclFreightRateChargeRepository,
)
from app.services.rms.sea_fcl_freight.schemas.remove_sea_fcl_freight_rate_charge import (
    RemoveSeaFclFreightRateChargeRequest,
    RemoveSeaFclFreightRateChargeResponse,
)


class RemoveSeaFclFreightRateCharge(AsyncBaseCommand):
    def __init__(self, request_dto: RemoveSeaFclFreightRateChargeRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.fcl_freight_charge_repo = SeaFclFreightRateChargeRepository(db_session=db_session)

    async def execute(self) -> RemoveSeaFclFreightRateChargeResponse:
        charge = await self.fcl_freight_charge_repo.find_by("id", self.request_dto.id)

        if not charge:
            raise AppValidationError(details={"error": "Charge not found"})

        charge = await self.fcl_freight_charge_repo.mark_as_inactive(charge)

        return RemoveSeaFclFreightRateChargeResponse.model_validate(charge)
