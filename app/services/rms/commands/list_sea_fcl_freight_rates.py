from collections.abc import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from utility_app.constants.enums.global_enums import ServiceType
from utility_app.constants.enums.location_enums import LocationFacilityType
from app.constants.enums.rms_enums import SeaFclFreightRateChargeState

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.models.sea_fcl_freight_rate_service import SeaFclFreightRateService
from app.services.rms.repositories.sea_fcl_freight_rate_repository import SeaFclFreightRateRepository

from app.services.rms.schemas.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRateRequest,
    ListSeaFclFreightRateResponse,
    DirectFilterFields,
    IndirectFilterFields,
)

from app.services.rms.schemas.sea_fcl_freight_rate import (
    ListSeaFclFreightRateRead,
    SeaFclFreightRateValidities,
    SeaFclFreightRateTotalPrice,
)

from app.utils.currency_conversion import get_converted_amount


class ListSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, request_dto: ListSeaFclFreightRateRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> ListSeaFclFreightRateResponse:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(SeaFclFreightRate).options(
            selectinload(SeaFclFreightRate.rate_detail),
            selectinload(SeaFclFreightRate.origin_location),
            selectinload(SeaFclFreightRate.pol_location2),
            selectinload(SeaFclFreightRate.pod_location1),
            selectinload(SeaFclFreightRate.destination_location),
            selectinload(SeaFclFreightRate.operator),
            selectinload(SeaFclFreightRate.commodity),
            selectinload(SeaFclFreightRate.container),
            selectinload(SeaFclFreightRate.current_rate_version),
            selectinload(SeaFclFreightRate.current_rate_services)
            .selectinload(SeaFclFreightRateService.sea_fcl_freight_rate_charges),
        )

        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

        total_count = await self.repo.find_total_count_by_query(query)

        query = self.repo.apply_sorting(query, sort_by, sort_order)
        query = query.offset((page - 1) * page_limit).limit(page_limit)

        rates = await self.repo.execute_query(query)

        return ListSeaFclFreightRateResponse(
            data=self._get_data(rates),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

    def _get_data(self, rates: Sequence[SeaFclFreightRate]) -> list[ListSeaFclFreightRateRead]:
        result: list[ListSeaFclFreightRateRead] = []

        for rate in rates:
            item = ListSeaFclFreightRateRead.model_validate(rate)

            current_version = rate.current_rate_version
            item.version_number = current_version.version_number
            item.rate_validities = SeaFclFreightRateValidities(
                validity_start_date=current_version.validity_start_date,
                validity_end_date=current_version.validity_end_date,
                validity_basis=current_version.validity_basis,
            )

            item.origin_seaport = self._get_origin_seaport(rate)
            item.destination_seaport = self._get_destination_seaport(rate)
            item.total_freight_price = self._get_total_freight_price(rate)
            item.total_price = self._get_total_price(rate)

            result.append(item)

        return result

    @staticmethod
    def _get_origin_seaport(rate: SeaFclFreightRate):
        if rate.origin_location and rate.origin_location.facility_type == LocationFacilityType.SEAPORT.value:
            return rate.origin_location
        return rate.pol_location2

    @staticmethod
    def _get_destination_seaport(rate: SeaFclFreightRate):
        if rate.destination_location and rate.destination_location.facility_type == LocationFacilityType.SEAPORT.value:
            return rate.destination_location
        return rate.pod_location1

    @staticmethod
    def _get_total_freight_price(rate: SeaFclFreightRate) -> SeaFclFreightRateTotalPrice | None:
        main_currency = "USD"
        total = 0.0

        freight_services = [
            s for s in rate.current_rate_services
            if s.service_type == ServiceType.SEA_FCL_FREIGHT.value
        ]
        if not freight_services:
            return None

        for charge in freight_services[0].sea_fcl_freight_rate_charges:
            if charge.state == SeaFclFreightRateChargeState.ACTIVE.value:
                total += get_converted_amount(charge.amount, charge.currency, main_currency)

        return SeaFclFreightRateTotalPrice(total_price=total, currency=main_currency)

    @staticmethod
    def _get_total_price(rate: SeaFclFreightRate) -> SeaFclFreightRateTotalPrice:
        main_currency = "USD"
        total = 0.0

        for service in rate.current_rate_services:
            if service.service_type != ServiceType.SEA_FCL_FREIGHT.value:
                continue

            for charge in service.sea_fcl_freight_rate_charges:
                if charge.state == SeaFclFreightRateChargeState.ACTIVE.value:
                    total += get_converted_amount(charge.value, charge.currency, main_currency)

        return SeaFclFreightRateTotalPrice(total_price=total, currency=main_currency)
