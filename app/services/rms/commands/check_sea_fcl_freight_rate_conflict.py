from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.list_sea_fcl_freight_rates import ListSeaFclFreightRates
from app.services.rms.repositories.sea_fcl_freight_rate_repository import SeaFclFreightRateRepository
from app.services.rms.schemas.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRateRequest,
    ListSeaFclFreightRateResponse,
)


class CheckSeaFclFreightRateConflict(AsyncBaseCommand):
    def __init__(self, sea_fcl_freight_rate_id: int, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.sea_fcl_freight_rate_id = sea_fcl_freight_rate_id
        self.fcl_freight_repo = SeaFclFreightRateRepository(db_session)

    async def execute(self) -> Optional[ListSeaFclFreightRateResponse]:
        fcl_freight_rate = await self.fcl_freight_repo.find_by("id", self.sea_fcl_freight_rate_id)

        if not fcl_freight_rate:
            raise AppValidationError(details={"error": "Freight rate not found"})

        conflict_rates = await self._get_conflict_rate(fcl_freight_rate)
        return conflict_rates[0] if conflict_rates else None

    async def _get_conflict_rate(self, fcl_freight_rate) -> list[ListSeaFclFreightRateResponse]:
        filters = {field: getattr(fcl_freight_rate, field) for field in self._get_conflict_params()}

        filters.update({
            "state": SeaFclFreightRateState.ACTIVE.value,
            "except_ids": [fcl_freight_rate.id],
            "validity_overlap": {
                "validity_start_date": fcl_freight_rate.current_rate_version.validity_start_date,
                "validity_end_date": fcl_freight_rate.current_rate_version.validity_end_date,
            },
        })

        list_dto = ListSeaFclFreightRateRequest.model_validate({"filters": filters, "page_limit": 1})

        command = ListSeaFclFreightRates(request_dto=list_dto, db_session=self.db_session)
        return await command.run()

    @staticmethod
    def _get_conflict_params() -> list[str]:
        return [
            "origin_location_id", "destination_location_id", "pol_location_id1", "pod_location_id1",
            "pol_location_id2", "pod_location_id2", "operator_id", "commodity_id", "container_id",
            "organization_id"
        ]
