from sqlalchemy.ext.asyncio import AsyncSession

from app.core.request_context import get_context_headers
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.commands.search_sea_fcl_freight_rates import (
    SearchSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.schemas.search_sea_fcl_freight_rates_schema import (
    SearchSeaFclFreightRatesDtoSchema,
    SearchSeaFclFreightRatesFilters,
)
from app.services.searches.search_sea_fcl_freight.helpers.build_locations_search_blocks import (
    build_route,
)
from app.services.searches.search_sea_fcl_freight.helpers.build_search_plans import (
    build_all_subroutes,
    build_search_plans,
    route_to_raw_locations,
)
from app.services.searches.search_sea_fcl_freight.schemas.save_sea_fcl_freight_rate_cards_schema import (
    SearchRoutesPlans,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementRead,
)


class FetchSearchSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, requirement_read: SearchSeaFclFreightRequirementRead, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.requirement_read = requirement_read

    # list[SearchSeaFclFreightRatesResponse]
    async def execute(self):
        routes = build_route(self.requirement_read)
        plans = build_search_plans(routes)
        sub_plans = build_all_subroutes(plans)
        containers_attributes = self.requirement_read.containers_attributes
        commodity_id: int
        container_id: int | list[int]
        tenant_entity_id: int

        container_ids = [ca.id for ca in containers_attributes]

        headers = get_context_headers()

        tenant_entity_id = headers.get("tenant_entity_id")

        filters = SearchSeaFclFreightRatesFilters(commodity_id=self.requirement_read.commodity_id,
                                                  container_id=container_ids,tenant_entity_id=tenant_entity_id, validity_start = self.requirement_read.validity_start
                                                )

        dto = SearchSeaFclFreightRatesDtoSchema(filters=filters, plan={})

        for plan in sub_plans:
            location_data = route_to_raw_locations(plan['route'])

            dto.plan = location_data

            rates_data = await SearchSeaFclFreightRates(dto=dto, db_session=self.db_session).run()

            if rates_data and rates_data.rates:
                search_routes_plans_data = SearchRoutesPlans(routes_plans=sub_plans,
                                                             applied_routes_plans=plan)

                return {"rates_data": rates_data, "search_routes_plans_data": search_routes_plans_data, }

        return {"rates_data": None, "search_routes_plans_data": None}
