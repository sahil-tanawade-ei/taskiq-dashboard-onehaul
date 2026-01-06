from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightCardsState, SearchSeaFclFreightServiceState
from app.extensions.base_command import AsyncBaseCommand
from app.services.operators.commands.list_tenant_operators import ListTenantOperators
from app.services.operators.schemas.list_tenant_operators import ListTenantOperatorsRequestDto
from app.services.searches.helper.fetch_week_days import fetch_week_ranges
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_rate_cards import \
    SearchSeaFclFreightRateCard
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import \
    SearchSeaFclFreightService
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import \
    SearchSeaFclFreightRateCardRepository
from app.services.searches.search_sea_fcl_freight.schemas.filters_config import (
    FiltersConfigRequest,
    FiltersConfigResponse,
    WeekRange,
)
from app.services.operators.schemas.list_tenant_operators import ListTenantOperatorsRequestDto, \
    AllowedFilterFields as OperatorAllowedFilterFields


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
                    SearchSeaFclFreightService.state == SearchSeaFclFreightServiceState.ACTIVE.value,
                    include_aliases=True,
                ),
            )
            .where(
                SearchSeaFclFreightRateCard.requirement_id
                == self.request_dto.requirement_id,
                SearchSeaFclFreightRateCard.state
                == SearchSeaFclFreightCardsState.ACTIVE.value,
            )
        )

        result = await self.rate_card_repo.execute_query(query=query)

        applicable_data = self._fetch_applicable_data(result)

        movement_types = self._fetch_moment_types()
        operators = await self._fetch_operators(applicable_data.get("operator_ids", []))
        week_ranges = self._fetch_week_ranges(applicable_data)

        return FiltersConfigResponse(week_ranges=week_ranges, movement_types=movement_types,
                                     operators=operators)

    def _fetch_applicable_data(self, result):
        max_validity_end_date = date.today()
        min_validity_end_date = date.today()
        operator_ids = set()
        for rate in result:
            if rate.validity_end_date and rate.validity_end_date.date() > max_validity_end_date:
                max_validity_end_date = rate.validity_end_date.date()
            if rate.validity_start_date and rate.validity_start_date.date() < min_validity_end_date:
                min_validity_end_date = rate.validity_start_date.date()

            if rate.operator_id:
                operator_ids.add(rate.operator_id)

        return {
            "max_validity_end_date": max_validity_end_date,
            "operator_ids": list(operator_ids),
            "min_validity_end_date": min_validity_end_date,

        }

    def _fetch_week_ranges(self, applicable_data: dict):
        max_validity_end_date = applicable_data.get("max_validity_end_date", date.today())
        min_validity_start_date = applicable_data.get("min_validity_end_date", date.today())
        week_ranges = fetch_week_ranges(min_validity_start_date, max_validity_end_date)
        week_ranges = [WeekRange(**w) for w in week_ranges]
        return week_ranges

    def _fetch_moment_types(self):
        return [movement_type for movement_type in SeaFclFreightRateMovementType]

    async def _fetch_operators(self, operator_ids: list) -> list:
        if not operator_ids:
            return []
        dto = ListTenantOperatorsRequestDto()
        filters = OperatorAllowedFilterFields(id=operator_ids)
        dto.filters = filters
        data = await ListTenantOperators(
            request_dto=dto,
            db_session=self.db_session,
        ).run()
        return data.data
