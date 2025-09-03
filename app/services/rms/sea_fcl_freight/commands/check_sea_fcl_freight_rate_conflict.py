from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.commands.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRateRead,
    ListSeaFclFreightRateRequest,
)


class CheckSeaFclFreightRateConflict(AsyncBaseCommand):
    def __init__(self, request: Request, sea_fcl_freight_rate_id: int, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request = request
        self.sea_fcl_freight_rate_id = sea_fcl_freight_rate_id

        self.fcl_freight_repo = SeaFclFreightRateRepository(db_session)

    async def execute(self) -> ListSeaFclFreightRateRead | None:
        query = (
            select(SeaFclFreightRate)
            .options(
                selectinload(SeaFclFreightRate.rate_detail),
                selectinload(SeaFclFreightRate.current_rate_version),
            )
            .where(SeaFclFreightRate.id == self.sea_fcl_freight_rate_id)
        )

        results = await self.fcl_freight_repo.execute_query(query)
        fcl_freight_rate = results[0] if results else None

        if not fcl_freight_rate:
            raise AppValidationError(details={"error": "Freight rate not found"})

        conflicted_rate = await self._get_conflict_rate(fcl_freight_rate)
        return conflicted_rate

    async def _get_conflict_rate(self, fcl_freight_rate) -> ListSeaFclFreightRateRead | None:
        filters = {field: getattr(fcl_freight_rate, field) for field in self._get_conflict_params()}

        rate_detail = fcl_freight_rate.rate_detail
        current_version = fcl_freight_rate.current_rate_version

        filters.update({
            "state": SeaFclFreightRateState.ACTIVE.value,
            "except_ids": [fcl_freight_rate.id],
            "organization_id": rate_detail.organization_id,
            "validity_overlap": {
                "validity_start_date": current_version.validity_start_date,
                "validity_end_date": current_version.validity_end_date,
            },
        })

        list_dto = ListSeaFclFreightRateRequest.model_validate({"filters": filters, "page_limit": 1})

        command = ListSeaFclFreightRates(request=self.request, request_dto=list_dto, db_session=self.db_session)
        result = await command.run()

        return result.data[0] if result.data else None

    @staticmethod
    def _get_conflict_params() -> list[str]:
        return [
            "origin_location_id", "destination_location_id", "origin_leg1_location_id", "origin_main_port_id",
            "destination_main_port_id", "destination_leg1_location_id", "operator_id", "commodity_id",
            "container_id"
        ]
