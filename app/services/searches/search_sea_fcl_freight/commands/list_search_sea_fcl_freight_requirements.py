from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_requirement import (
    SearchSeaFclFreightRequirement,
)
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_requirement_repository import (
    SearchSeaFclFreightRequirementRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.list_rate_cards_schema import (
    DirectFilterFields,
    IndirectFilterFields,
)
from app.services.searches.search_sea_fcl_freight.schemas.list_search_sea_fcl_freight_requirements import (
    ListSearchSeaFclFreightRequirementsRequest,
    ListSearchSeaFclFreightRequirementsResponse,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    ListSearchSeaFclFreightRequirementRead,
)


class ListSearchSeaFclFreightRequirements(AsyncBaseCommand):
    def __init__(self, request_dto: ListSearchSeaFclFreightRequirementsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, request_dto=request_dto, with_transaction=False)
        self.repo = SearchSeaFclFreightRequirementRepository(db_session=db_session)

    async def execute(self) -> ListSearchSeaFclFreightRequirementsResponse:
        filters = self.request_dto.filters
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(SearchSeaFclFreightRequirement).options(
            selectinload(SearchSeaFclFreightRequirement.origin_location),
            selectinload(SearchSeaFclFreightRequirement.destination_location),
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

        requirements = await self.repo.execute_query(query=query)

        page = self.request_dto.page
        page_limit = self.request_dto.page_limit
        total_pages = (total_count + page_limit - 1) // page_limit

        return ListSearchSeaFclFreightRequirementsResponse(
            data=[ListSearchSeaFclFreightRequirementRead.model_validate(req) for req in requirements],
            page=page,
            page_limit=page_limit,
            total_count=total_count,
            total_pages=total_pages,
        )
