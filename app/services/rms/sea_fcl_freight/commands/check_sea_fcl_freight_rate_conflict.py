from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.rms_enums import (
    RateConflictConflictType,
    RateConflictResourceType,
    SeaFclFreightRateState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_conflict import CreateRateConflict
from app.services.rms.schemas.create_rate_conflict import CreateRateConflictRequest
from app.services.rms.sea_fcl_freight.commands.get_sea_fcl_freight_rate_conflict_type import (
    GetSeaFclFreightRateConflictType,
)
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
    def __init__(self, sea_fcl_freight_rate_id: int, db_session: AsyncSession, current_tenant_id: int | None = None) -> None:
        super().__init__(db_session, False)
        self.sea_fcl_freight_rate_id = sea_fcl_freight_rate_id
        self.current_tenant_id = current_tenant_id
        self.fcl_freight_repo = SeaFclFreightRateRepository(db_session)

    async def execute(self) -> dict[str, Any]:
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

        if conflicted_rate:
            await self._create_rate_conflict(fcl_freight_rate, conflicted_rate)

        return {
            "is_conflict": bool(conflicted_rate),
        }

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
        list_dto.current_entity_id = self.current_tenant_id
        command = ListSeaFclFreightRates(request_dto=list_dto, db_session=self.db_session)
        result = await command.run()

        return result.data[0] if result.data else None

    async def _create_rate_conflict(
            self, fcl_freight_rate: SeaFclFreightRate,
            conflicted_rate: ListSeaFclFreightRateRead
    ):
        conflict_type = await self.find_conflict_type(fcl_freight_rate, conflicted_rate)

        dto = CreateRateConflictRequest.model_validate(
            {
                "rate_detail_id": fcl_freight_rate.rate_detail_id,
                "resource_type": RateConflictResourceType.SEA_FCL_FREIGHT,
                "resource_id": fcl_freight_rate.id,
                "conflicted_resource_id": conflicted_rate.id,
                "conflict_type": conflict_type.value,
            }
        )
        command = CreateRateConflict(request_dto=dto, db_session=self.db_session)
        await command.run()

    async def find_conflict_type(self, fcl_freight_rate, conflicted_rate) -> RateConflictConflictType:
        conflict_type = await GetSeaFclFreightRateConflictType(
            new_rate_id=fcl_freight_rate.id,
            conflicted_rate_id=conflicted_rate.id,
            db_session=self.db_session
        ).run()

        return conflict_type

    @staticmethod
    def _get_conflict_params() -> list[str]:
        return [
            "origin_location_id", "destination_location_id", "origin_leg1_location_id", "origin_main_port_id",
            "destination_main_port_id", "destination_leg1_location_id", "operator_id", "commodity_id",
            "container_id", "trade_type", "movement_type", "movement_via_location_ids", "origin_transportation_mode1",
            "origin_transportation_mode2", "destination_transportation_mode1", "destination_transportation_mode2",
        ]
