from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_user import OrganizationUser
from app.services.searches.models.search import Search
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_requirement import (
    SearchSeaFclFreightRequirement,
)
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_requirement_repository import (
    SearchSeaFclFreightRequirementRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.get_requirement import (
    GetRequirementRequest,
    GetRequirementResponse,
)


class GetRequirement(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetRequirementRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.fcl_freight_requirement_repo = SearchSeaFclFreightRequirementRepository(db_session=self.db_session)

    async def execute(self) -> GetRequirementResponse | dict:
        query = (
            select(SearchSeaFclFreightRequirement)
            .options(
                selectinload(SearchSeaFclFreightRequirement.origin_location),
                selectinload(SearchSeaFclFreightRequirement.destination_location),
                selectinload(SearchSeaFclFreightRequirement.destination_leg1_location),
                selectinload(SearchSeaFclFreightRequirement.origin_leg1_location),
                selectinload(SearchSeaFclFreightRequirement.origin_main_port),
                selectinload(SearchSeaFclFreightRequirement.destination_main_port),
                selectinload(SearchSeaFclFreightRequirement.search).options(
                    selectinload(Search.organization),
                    selectinload(Search.organization_persona),
                    selectinload(Search.organization_user).options(
                        selectinload(OrganizationUser.user)
                    ),
                ),
                selectinload(SearchSeaFclFreightRequirement.commodity),
            )
            .where(SearchSeaFclFreightRequirement.id == self.request_dto.requirement_id)
        )

        result = await self.fcl_freight_requirement_repo.execute_query(query, single_result=True)

        if not result:
            return {}

        return GetRequirementResponse.model_validate(result)
