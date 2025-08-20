from datetime import datetime
from typing import Any

from sqlalchemy import Date, Select, and_, cast, or_

from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.containers.models.tenant_container import TenantContainer
from app.services.locations.models.tenant_location import TenantLocation
from app.services.operators.models.tenant_operator import TenantOperator
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.models.sea_fcl_freight_rate_version import SeaFclFreightRateVersion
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

    async def mark_as_inactive(self, sea_fcl_freight_rate: SeaFclFreightRate) -> SeaFclFreightRateRead:
        sea_fcl_freight_rate.state = SeaFclFreightRateState.INACTIVE.value
        updated_sea_fcl_freight_rate = await self.add_and_flush(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)

    @staticmethod
    def apply_validity_overlap_filter(query: Select, validity_overlap: dict[str, Any]) -> Select:
        start_date = validity_overlap["validity_start_date"]
        end_date = validity_overlap["validity_end_date"]

        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)

        overlap_condition = and_(
            cast(SeaFclFreightRateVersion.validity_start_date, Date) <= end_date.date(),
            cast(SeaFclFreightRateVersion.validity_end_date, Date) >= start_date.date()
        )

        return query.join(SeaFclFreightRate.current_rate_version).where(overlap_condition)

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_term = f"%{search_query.strip()}%" if search_query else "%"

        query = (
            query.join(SeaFclFreightRate.origin_location)
            .join(SeaFclFreightRate.destination_location)
            .join(SeaFclFreightRate.origin_main_port)
            .join(SeaFclFreightRate.destination_main_port)
            .join(SeaFclFreightRate.commodity)
            .join(SeaFclFreightRate.operator)
            .join(SeaFclFreightRate.container)
        )

        query = query.where(
            or_(
                SeaFclFreightRate.serial_id.ilike(search_term),
                SeaFclFreightRate.origin_location.has(TenantLocation.display_name.ilike(search_term)),
                SeaFclFreightRate.destination_location.has(TenantLocation.display_name.ilike(search_term)),
                SeaFclFreightRate.origin_main_port.has(TenantLocation.display_name.ilike(search_term)),
                SeaFclFreightRate.destination_main_port.has(TenantLocation.display_name.ilike(search_term)),
                SeaFclFreightRate.commodity.has(TenantCommodity.code.ilike(search_term)),
                SeaFclFreightRate.operator.has(TenantOperator.name.ilike(search_term)),
                SeaFclFreightRate.container.has(TenantContainer.name.ilike(search_term)),
            )
        )

        return query
