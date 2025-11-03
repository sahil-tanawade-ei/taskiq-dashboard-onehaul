from datetime import datetime
from typing import Any

from sqlalchemy import Date, Select, String, and_, cast, or_, func, Sequence
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import update
from utility_app.services.locations.schemas.list_locations import ListLocationsRequestDto
from app.constants.enums.rms_enums import SeaFclFreightRateState, SeaFclFreightRateServiceRateSourceType
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.containers.models.tenant_container import TenantContainer
from app.services.locations.models.tenant_location import TenantLocation
from app.services.operators.models.tenant_operator import TenantOperator
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_charge import SeaFclFreightRateCharge
from app.services.rms.models.rate_one_assist_detail import RateOneAssistDetail
from app.services.rms.sea_fcl_freight.hooks.sea_fcl_freight_rate_hook import SeaFclFreightRateHook
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.models.rate_detail import RateDetail
from app.services.users.models.user import User
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersion,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_service import (
    SeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import (
    SeaFclFreightRateCreate,
    SeaFclFreightRateRead,
    SeaFclFreightRateUpdate, SeaFclFreightRateUpdateState,
)
from app.services.locations.commands.list_tenant_locations import ListTenantLocations


class SeaFclFreightRateRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=SeaFclFreightRate)
        self.hook = SeaFclFreightRateHook(db_session=db_session)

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
        updated_sea_fcl_freight_rate = await self.update_columns(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)

    async def update_sea_fcl_freight_rate(
            self, sea_fcl_freight_rate_id: int, update_dto: SeaFclFreightRateUpdate
    ) -> SeaFclFreightRateRead:
        sea_fcl_freight_rate = await self.find_by('id', sea_fcl_freight_rate_id)

        if not sea_fcl_freight_rate:
            raise AppValidationError(f"Sea FCL Freight Rate with id {sea_fcl_freight_rate_id} does not exist.")

        for key, value in update_dto.to_dict(exclude_unset=True).items():
            setattr(sea_fcl_freight_rate, key, value)

        updated_sea_fcl_freight_rate = await self.update_and_flush(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)

    async def update_sea_fcl_freight_rate_state(
            self, update_dto: SeaFclFreightRateUpdateState
    ) -> SeaFclFreightRateRead:
        sea_fcl_freight_rate = await self.find_by('id', update_dto.id)

        if not sea_fcl_freight_rate:
            raise AppValidationError(f"Sea FCL Freight Rate with id {update_dto.id} does not exist.")

        sea_fcl_freight_rate.state = update_dto.state

        updated_sea_fcl_freight_rate = await self.update(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)

    async def mark_as_active(self, sea_fcl_freight_rate: SeaFclFreightRate) -> SeaFclFreightRateRead:
        sea_fcl_freight_rate.state = SeaFclFreightRateState.ACTIVE.value
        updated_sea_fcl_freight_rate = await self.update_and_flush(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)

    async def mark_as_inactive(self, sea_fcl_freight_rate: SeaFclFreightRate) -> SeaFclFreightRateRead:
        sea_fcl_freight_rate.state = SeaFclFreightRateState.INACTIVE.value
        updated_sea_fcl_freight_rate = await self.update_columns(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(updated_sea_fcl_freight_rate)

    async def upgrade_current_version(self, sea_fcl_freight_rate_id: int) -> SeaFclFreightRateRead:
        query = (
            select(SeaFclFreightRate)
            .options(selectinload(SeaFclFreightRate.current_rate_version))
            .where(SeaFclFreightRate.id == sea_fcl_freight_rate_id)
        )
        results = await self.execute_query(query)
        sea_fcl_freight_rate = results[0] if results else None

        if not sea_fcl_freight_rate:
            raise AppValidationError(
                details={
                    "sea_fcl_freight_rate_id": f"Sea FCL Freight Rate with id {sea_fcl_freight_rate_id} does not exist."
                }
            )

        version = sea_fcl_freight_rate.current_rate_version

        if not version:
            raise AppValidationError(
                details={"current_rate_version": "No current version found for this Sea FCL Freight Rate."}
            )

        version.version_number = (version.version_number or 0) + 0.1

        await self.update_and_flush(version)
        await self.update_and_flush(sea_fcl_freight_rate)

        return SeaFclFreightRateRead.model_validate(sea_fcl_freight_rate)

    async def mark_rate_details_rates_inactive(self, rate_detail_id: int):
        stmt = (
            update(SeaFclFreightRate)
            .where(SeaFclFreightRate.rate_detail_id == rate_detail_id)
            .values(state=SeaFclFreightRateState.DRAFT_INACTIVE.value)
        )

        await self.db_session.execute(stmt)

    @staticmethod
    def apply_source_validity_overlap_filter(query: Select, source_validation_overlap: dict[str, Any]) -> Select:
        start_date = source_validation_overlap["source_validity_start_date"]
        end_date = source_validation_overlap["source_validity_end_date"]

        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)

        overlap_condition = and_(
            cast(RateDetail.source_valid_from, Date) <= end_date.date(),
            cast(RateDetail.source_valid_to, Date) >= start_date.date()
        )

        return query.join(SeaFclFreightRate.current_rate_version).where(overlap_condition)

    @staticmethod
    def apply_addition_overlap_filter(query: Select, addition_overlap: dict[str, Any]) -> Select:
        start_date = addition_overlap["addition_start_date"]
        end_date = addition_overlap["addition_end_date"]

        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)

        overlap_condition = and_(
            cast(RateDetail.updated_at, Date) <= end_date.date(),
            cast(RateDetail.updated_at, Date) >= start_date.date()
        )
        return query.where(overlap_condition)

    @staticmethod
    def apply_rate_source_filter(query: Select, rate_source: str) -> Select:
        if rate_source:
            return query.where(RateDetail.rate_source == rate_source)

    @staticmethod
    def apply_rate_source_id_filter(query: Select, rate_source_id: str) -> Select:
        if rate_source_id:
            return query.where(RateDetail.rate_source_id == rate_source_id)

    @staticmethod
    def apply_rate_addition_mode_filter(query: Select, rate_addition_mode: str) -> Select:
        if rate_addition_mode:
            return query.where(RateDetail.rate_addition_mode == rate_addition_mode)

    @staticmethod
    def apply_validity_basis_filter(query: Select, validity_basis: str) -> Select:
        if validity_basis:
            return query.join(SeaFclFreightRate.current_rate_version).where(
                SeaFclFreightRateVersion.validity_basis == validity_basis)

    @staticmethod
    def apply_added_by_user_id_filter(query: Select, added_by_user_id: str) -> Select:
        if added_by_user_id:
            return query.join(RateDetail.added_by_user).where(RateDetail.added_by_user_id == added_by_user_id)

    @staticmethod
    def apply_procuring_entity_id_filter(query: Select, procuring_entity_id: str) -> Select:
        if procuring_entity_id:
            return query.join(RateDetail.added_by_user).where(RateDetail.procuring_entity_id == procuring_entity_id)

    @staticmethod
    def apply_procured_by_user_id_filter(query: Select, procured_by_user_id: str) -> Select:
        if procured_by_user_id:
            return query.join(RateDetail.added_by_user).where(RateDetail.procured_by_user_id == procured_by_user_id)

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

        location_fields = [
            SeaFclFreightRate.origin_location,
            SeaFclFreightRate.destination_location,
            SeaFclFreightRate.origin_main_port,
            SeaFclFreightRate.destination_main_port,
            SeaFclFreightRate.origin_leg1_location,
            SeaFclFreightRate.destination_leg1_location
        ]

        location_conditions = [
            field.has(
                or_(
                    TenantLocation.display_name.ilike(search_term),
                    TenantLocation.unlo_code.ilike(search_term),
                    TenantLocation.country.has(
                        or_(
                            TenantLocation.display_name.ilike(search_term),
                            TenantLocation.unlo_code.ilike(search_term),
                            TenantLocation.country_code.ilike(search_term),
                        )
                    ),
                )
            )
            for field in location_fields
        ]

        rate_source_condition = RateDetail.rate_source_id.ilike(search_term)
        rate_validities_condition = SeaFclFreightRate.current_rate_version.has(
            SeaFclFreightRateVersion.validity_basis.ilike(search_term))
        movement_type_condition = SeaFclFreightRate.movement_type.ilike(search_term)
        added_by_user_condition = RateDetail.added_by_user.has(
            or_(
                User.name.ilike(search_term)
            )
        )
        query = query.where(
            or_(
                cast(SeaFclFreightRate.serial_id, String).ilike(search_term),
                *location_conditions,
                rate_source_condition,
                rate_validities_condition,
                movement_type_condition,
                added_by_user_condition,
                SeaFclFreightRate.commodity.has(
                    or_(
                        TenantCommodity.code.ilike(search_term),
                        TenantCommodity.description.ilike(search_term),
                    )
                ),
                SeaFclFreightRate.operator.has(
                    or_(
                        TenantOperator.name.ilike(search_term),
                        TenantOperator.abbreviation.ilike(search_term),
                    )
                ),
                SeaFclFreightRate.container.has(
                    or_(
                        TenantContainer.name.ilike(search_term),
                        TenantContainer.default_short_code.ilike(search_term),
                        TenantContainer.container_type.ilike(search_term)
                    )
                ),
            )
        )

        return query

    @staticmethod
    def apply_services_filter(query: Select, services: dict[str, Any]) -> Select:

        conditions = []

        for service in services:
            service_type = service["service_type"]
            applicable_at = service["applicable_at"]
            conditions.append(
                SeaFclFreightRate.current_rate_services.any(
                    and_(
                        SeaFclFreightRateService.service_type == service_type,
                        SeaFclFreightRateService.applicable_at == applicable_at,
                        or_(
                            SeaFclFreightRateCharge.sea_fcl_freight_rate_service_id == SeaFclFreightRateService.id,
                            SeaFclFreightRateService.rate_source_type == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value,
                        )
                    ),
                )
            )

        return query.where(or_(*conditions))

    @staticmethod
    def apply_origin_id_filter(query: Select, origin_id: int | list[int] | None) -> Select:

        if not origin_id:
            return query

        if isinstance(origin_id, int):
            conditions = [
                SeaFclFreightRate.origin_location_id == origin_id,
                SeaFclFreightRate.origin_leg1_location_id == origin_id,
                SeaFclFreightRate.origin_main_port_id == origin_id,
            ]
        else:
            conditions = [
                SeaFclFreightRate.origin_location_id.in_(origin_id),
                SeaFclFreightRate.origin_leg1_location_id.in_(origin_id),
                SeaFclFreightRate.origin_main_port_id.in_(origin_id),
            ]

        return query.where(or_(*conditions))

    @staticmethod
    def apply_destination_id_filter(query: Select, destination_id: int | list[int] | None) -> Select:

        if not destination_id:
            return query

        if isinstance(destination_id, int):
            conditions = [
                SeaFclFreightRate.destination_location_id == destination_id,
                SeaFclFreightRate.destination_leg1_location_id == destination_id,
                SeaFclFreightRate.destination_main_port_id == destination_id,
            ]
        else:
            conditions = [
                SeaFclFreightRate.destination_location_id.in_(destination_id),
                SeaFclFreightRate.destination_leg1_location_id.in_(destination_id),
                SeaFclFreightRate.destination_main_port_id.in_(destination_id),
            ]

        return query.where(or_(*conditions))

    @staticmethod
    def apply_movement_via_location_ids_filter(query: Select, movement_via_location_ids: list[int]) -> Select:

        if not movement_via_location_ids:
            return query
        if isinstance(movement_via_location_ids, int):
            return query.where(SeaFclFreightRate.movement_via_location_ids.any(movement_via_location_ids))

        if isinstance(movement_via_location_ids, (list)) and len(movement_via_location_ids) > 0:
            return query.where(SeaFclFreightRate.movement_via_location_ids.overlap(movement_via_location_ids))

        return query

    async def set_movement_via_locations(self, rates: list[SeaFclFreightRate]) -> None:
        all_ids: set[int] = set()
        for r in rates:
            ids = r.movement_via_location_ids or []
            for i in ids:
                try:
                    all_ids.add(int(i))
                except (TypeError, ValueError):
                    continue

        if not all_ids:
            for r in rates:
                r.movement_via_locations = []
            return

        req = ListLocationsRequestDto(filters={"id": list(all_ids)})
        locations = await ListTenantLocations(request_dto=req, db_session=self.db_session).run()
        loc_map = {loc.id: loc for loc in locations.data}

        for r in rates:
            ids = r.movement_via_location_ids or []
            attached = [loc_map[int(i)] for i in ids if int(i) in loc_map]
            r.movement_via_locations = attached
