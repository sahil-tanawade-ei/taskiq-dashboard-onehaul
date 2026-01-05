from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from utility_app.services.locations.schemas.list_locations import (
    AllowedFilterFields as LocationAllowedFilterFields,
)

from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightCardsState
from app.extensions.base_command import AsyncBaseCommand
from app.services.currencies.commands.list_tenant_currencies import ListTenantCurrencies
from app.services.currencies.schemas.list_tenant_currencies import (
    AllowedFilterFields as CurrencyAllowedFilterFields,
)
from app.services.currencies.schemas.list_tenant_currencies import ListTenantCurrenciesRequestDto
from app.services.locations.commands.list_tenant_locations import ListTenantLocations
from app.services.locations.schemas.tenant_location import TenantLocationRequestDto
from app.services.operators.schemas.tenant_operator import TenantOperatorRead
from app.services.searches.search_sea_fcl_freight.commands.filters_configs import FiltersConfigs
from app.services.searches.search_sea_fcl_freight.helpers.routes_builder import set_routes_response
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_rate_cards import (
    SearchSeaFclFreightRateCard,
)
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import (
    SearchSeaFclFreightService,
)
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import (
    SearchSeaFclFreightRateCardRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.filters_config import FiltersConfigRequest
from app.services.searches.search_sea_fcl_freight.schemas.list_rate_cards_schema import (
    ApplicableFilters,
    DirectFilterFields,
    IndirectFilterFields,
    ListRateCardsRequest,
    ListRateCardsResponse,
    ListRateCardsResponseObject,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesRead,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import (
    SearchSeaFclFreightServiceSummary,
)


class ListRateCards(AsyncBaseCommand):
    def __init__(self, request_dto: ListRateCardsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchSeaFclFreightRateCardRepository(self.db_session)

    async def execute(self) -> ListRateCardsResponse:
        filters = self.request_dto.filters
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = (
            select(SearchSeaFclFreightRateCard)
            .options(
                selectinload(SearchSeaFclFreightRateCard.routes),

                selectinload(SearchSeaFclFreightRateCard.sea_fcl_freight_services)
                .selectinload(SearchSeaFclFreightService.operator)
            ).where(SearchSeaFclFreightRateCard.state == SearchSeaFclFreightCardsState.ACTIVE.value)
        )

        query = self.repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.repo.find_total_count_by_query(query=query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)
        query = self.repo.apply_sorting(query, sort_by, sort_order)

        rate_cards = await self.repo.execute_query(query=query)

        response = await self._build_response(rate_cards)

        page = self.request_dto.page
        page_limit = self.request_dto.page_limit
        total_pages = (total_count + page_limit - 1) // page_limit

        base_currency = await  self.fetch_base_currency(response)

        applicable_filters = await self.fetch_applicable_filters(response)
        # If/when applicable filters are implemented, set them on the response object
        # response.applicable_filters = applicable_filters

        return ListRateCardsResponse(data=response,
                                     total_count=total_count,
                                     page=page,
                                     page_limit=page_limit,
                                     total_pages=total_pages,
                                     base_currency=base_currency,
                                     primary_service_currency=base_currency,
                                     applicable_filters=applicable_filters)

    async def _build_response(self, rate_cards):
        location_id_mappings = await self.fetch_tenant_locations(rate_cards)

        response = []
        for card in rate_cards:
            response_dto = ListRateCardsResponseObject.model_validate(card)
            route_details_list = self._fetch_all_routes_details(card, location_id_mappings)
            response_dto.route_data = route_details_list
            services = self._fetch_services_details(card)
            response_dto.services_data = services

            operator = card.sea_fcl_freight_services[0].operator
            response_dto.operator_data = TenantOperatorRead(**operator.to_dict())
            response_dto.movement_type = card.sea_fcl_freight_services[0].movement_type
            response.append(response_dto)

        return response

    async def fetch_tenant_locations(self, rate_cards):
        location_ids = set()

        for card in rate_cards:
            for route in card.routes:
                if route.origin_location_id is not None:
                    location_ids.add(route.origin_location_id)
                if route.destination_location_id is not None:
                    location_ids.add(route.destination_location_id)

        filters = LocationAllowedFilterFields(id=list(location_ids))
        dto = TenantLocationRequestDto(filters=filters)
        response = await ListTenantLocations(request_dto=dto, db_session=self.db_session).execute()

        location_id_mappings = {
            location.id: location
            for location in response.data
        }

        return location_id_mappings

    def _fetch_services_details(self, card):
        services = []
        for service in card.sea_fcl_freight_services:
            dto = service.to_dict()
            dto['rate_card_id'] = card.id

            service_response_dto = SearchSeaFclFreightServiceSummary(
                **dto
            )
            services.append(service_response_dto)
        return services

    def _fetch_all_routes_details(self, card, location_id_mappings):

        routes = [SearchSeaFclFreightRoutesRead(**route.to_dict()) for route in card.routes]

        response = set_routes_response(routes, location_id_mappings)
        return response

    async def fetch_base_currency(self, response):
        if not response or not response[0].services_data:
            return None
        primary_service = response[0].services_data[0]
        all_services_total_amount_currency = primary_service.all_services_total_amount_currency
        total_amount_currency = primary_service.total_amount_currency

        filters = CurrencyAllowedFilterFields(alphabetic_code=all_services_total_amount_currency)

        dto = ListTenantCurrenciesRequestDto(filters=filters)

        response = await ListTenantCurrencies(request_dto=dto, db_session=self.db_session).run()
        return response.data[0]

    async def fetch_applicable_filters(self, rate_cards: list[ListRateCardsResponseObject]):
        dto = FiltersConfigRequest(rate_cards=rate_cards)
        response = await FiltersConfigs(
            request_dto=dto,
            db_session=self.db_session
        ).run()

        return ApplicableFilters.model_validate(response)
