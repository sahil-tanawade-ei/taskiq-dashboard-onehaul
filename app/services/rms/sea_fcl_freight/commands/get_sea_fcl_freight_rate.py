from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location import TenantLocation
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from utility_app.constants.enums.global_enums import ServiceType
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummary,
)

from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate import (
    GetSeaFclFreightRateRequest,
    GetSeaFclFreightRateResponse,
)


class GetSeaFclFreightRate(AsyncBaseCommand):
    def __init__(self, request_dto: GetSeaFclFreightRateRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightRateResponse:
        query = (
            select(SeaFclFreightRate)
            .options(
                *self._load_tenant_location(SeaFclFreightRate.movement_via_location),
                *self._load_tenant_location(SeaFclFreightRate.origin_location),
                *self._load_tenant_location(SeaFclFreightRate.origin_leg1_location),
                *self._load_tenant_location(SeaFclFreightRate.origin_main_port),
                *self._load_tenant_location(SeaFclFreightRate.destination_main_port),
                *self._load_tenant_location(SeaFclFreightRate.destination_leg1_location),
                *self._load_tenant_location(SeaFclFreightRate.destination_location),
                selectinload(SeaFclFreightRate.operator),
                selectinload(SeaFclFreightRate.commodity),
                selectinload(SeaFclFreightRate.container),
                selectinload(SeaFclFreightRate.current_rate_services),
            )
            .where(SeaFclFreightRate.id == self.request_dto.id)
        )

        result = await self.db_session.execute(query)
        sea_fcl_freight_rate = result.scalars().first()

        if sea_fcl_freight_rate is None:
            raise AppValidationError(
                f"Sea FCL freight rate with id {self.request_dto.id} does not exist."
            )

        services = sea_fcl_freight_rate.current_rate_services

        unsorted_services = []

        for service in services:
            unsorted_services.append(self._service_name_sort_key(service))

        sorted_services = self._sort_services(unsorted_services)
        sea_fcl_freight_rate.services = sorted_services
        await self.sea_fcl_freight_rate_repo.set_movement_via_locations([sea_fcl_freight_rate])
        return GetSeaFclFreightRateResponse.model_validate(sea_fcl_freight_rate).model_dump(
            exclude={"services": {"__all__": {"service_sort_key"}}}
        )

    @staticmethod
    def _load_tenant_location(path):
        return [
            selectinload(path),
            selectinload(path).selectinload(TenantLocation.region),
            selectinload(path).selectinload(TenantLocation.sub_region),
            selectinload(path).selectinload(TenantLocation.country),
        ]

    @staticmethod
    def _service_name_sort_key(service) -> str | None:
        key = f"{service.service_type}"

        if service.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            service_name = key
        elif service.service_type == ServiceType.SEA_FCL_LOCAL.value:
            service_name = f"{service.applicable_at}-{key}"
        elif service.service_type == ServiceType.HAULAGE_FREIGHT.value:
            service_name = f"{service.applicable_at}-{key}-l{service.transportation_leg}"
        else:
            service_name = None
        summary = SeaFclFreightRateServiceReadSummary.model_validate(service)
        summary.service_sort_key = service_name
        return summary

    @staticmethod
    def _sort_services(services):
        keys = [
            "sea_fcl_freight",
            "origin-haulage_freight-l1",
            "origin-haulage_freight-l2",
            "origin-sea_fcl_local",
            "destination-sea_fcl_local",
            "destination-haulage_freight-l2",
            "destination-haulage_freight-l1",
        ]
        key_order = {key: i for i, key in enumerate(keys)}

        def service_sorter(service):
            return key_order.get(service.service_sort_key, len(keys))

        return sorted(services, key=service_sorter)
    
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

        q = (
            select(TenantLocation)
            .where(TenantLocation.id.in_(list(all_ids)))
            .options(
                selectinload(TenantLocation.region),
                selectinload(TenantLocation.sub_region),
                selectinload(TenantLocation.country),
            )
        )
        locations = await self.repo.execute_query(q)
        loc_map = {loc.id: loc for loc in locations}

        for r in rates:
            ids = r.movement_via_location_ids or []
            attached = [loc_map[int(i)] for i in ids if int(i) in loc_map]
            r.movement_via_locations = attached
