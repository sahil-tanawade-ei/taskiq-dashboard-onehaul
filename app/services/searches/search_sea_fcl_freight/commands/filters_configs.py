from datetime import date, timedelta
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.constants.enums.search_sea_fcl_freight import (
    SearchSeaFclFreightCardsState,
    SearchSeaFclFreightServiceState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.operators.commands.list_tenant_operators import ListTenantOperators
from app.services.searches.helper.fetch_week_days import fetch_week_ranges
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_rate_cards import (
    SearchSeaFclFreightRateCard,
)
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import (
    SearchSeaFclFreightService,
)
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import (
    SearchSeaFclFreightRateCardRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.filters_config import (
    FiltersConfigRequest,
    FiltersConfigResponse,
    WeekRange,
    ValidityDateRange,
    PriceRange,
)
from app.services.operators.schemas.list_tenant_operators import (
    ListTenantOperatorsRequestDto,
    AllowedFilterFields as OperatorAllowedFilterFields,
)


class FiltersConfigs(AsyncBaseCommand):
    def __init__(self, request_dto: FiltersConfigRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_card_repo = SearchSeaFclFreightRateCardRepository(db_session=db_session)

    async def execute(self) -> FiltersConfigResponse:
        query = (
            select(SearchSeaFclFreightRateCard)
            .options(
                selectinload(SearchSeaFclFreightRateCard.sea_fcl_freight_services),
                with_loader_criteria(
                    SearchSeaFclFreightService,
                    SearchSeaFclFreightService.state
                    == SearchSeaFclFreightServiceState.ACTIVE.value,
                    include_aliases=True,
                ),
            )
            .where(
                SearchSeaFclFreightRateCard.requirement_id == self.request_dto.requirement_id,
                SearchSeaFclFreightRateCard.state
                == SearchSeaFclFreightCardsState.ACTIVE.value,
            )
        )

        rate_cards = await self.rate_card_repo.execute_query(query=query)
        if not rate_cards:
            return FiltersConfigResponse()

        applicable_data = self._fetch_applicable_data(rate_cards)

        return FiltersConfigResponse.model_validate(
            {
                "week_ranges": self._fetch_week_ranges(applicable_data),
                "movement_types": self._fetch_movement_types(),
                "operators": await self._fetch_operators(applicable_data["operator_ids"]),
                "date_range": applicable_data["date_range"],
                "price_range": applicable_data["price_range"],
                "included_services": applicable_data["included_services"]
            }
        )

    @staticmethod
    def _fetch_applicable_data(rate_cards: Iterable[SearchSeaFclFreightRateCard]) -> dict:
        today = date.today()

        min_validity_date = today
        max_validity_date = today

        min_price = float("inf")
        max_price = float("-inf")

        operator_ids: set[int] = set()
        included_services: set[str] = set()

        for rate in rate_cards:
            if rate.validity_start_date:
                min_validity_date = min(
                    min_validity_date, rate.validity_start_date.date()
                )

            if rate.validity_end_date:
                max_validity_date = max(
                    max_validity_date, rate.validity_end_date.date()
                )

            if rate.operator_id:
                operator_ids.add(rate.operator_id)

            for service in rate.sea_fcl_freight_services or []:
                amount = service.total_amount or 0
                min_price = min(min_price, amount)
                max_price = max(max_price, amount)

                for included_service in service.included_services or []:
                    included_services.add(included_service)

        if (max_validity_date - min_validity_date).days > 28:
            max_validity_date = min_validity_date + timedelta(days=28)

        price_range = PriceRange(
            min_price=0 if min_price == float("inf") else min_price,
            max_price=0 if max_price == float("-inf") else max_price,
        )

        date_range = ValidityDateRange(
            min_validity_date=min_validity_date,
            max_validity_date=max_validity_date,
        )

        return {
            "operator_ids": list(operator_ids),
            "date_range": date_range,
            "price_range": price_range,
            "included_services": list(included_services),
            "min_validity_date": min_validity_date,
            "max_validity_date": max_validity_date,
        }

    @staticmethod
    def _fetch_week_ranges(applicable_data: dict) -> list[WeekRange]:
        week_ranges = fetch_week_ranges(
            applicable_data["min_validity_date"],
            applicable_data["max_validity_date"],
        )
        return [WeekRange(**week) for week in week_ranges]

    @staticmethod
    def _fetch_movement_types() -> list:
        return list(SeaFclFreightRateMovementType)

    async def _fetch_operators(self, operator_ids: list[int]) -> list:
        if not operator_ids:
            return []

        dto = ListTenantOperatorsRequestDto(
            filters=OperatorAllowedFilterFields(id=operator_ids),
            page_limit=len(operator_ids)
        )

        response = await ListTenantOperators(
            request_dto=dto,
            db_session=self.db_session,
        ).run()

        return response.data
