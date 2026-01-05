from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_requirement_repository import (
    SearchSeaFclFreightRequirementRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.create_search_sea_fcl_freight_requirement_schema import (
    CreateSearchSeaFclFreightRequirementRequest,
    CreateSearchSeaFclFreightRequirementResponse,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementCreate,
)


class CreateSearchSeaFclFreightRequirement(AsyncBaseCommand):

    def __init__(self, request_dto: CreateSearchSeaFclFreightRequirementRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchSeaFclFreightRequirementRepository(db_session=db_session)

    async def execute(self) -> CreateSearchSeaFclFreightRequirementResponse:
        create_dto = SearchSeaFclFreightRequirementCreate(**self.request_dto.to_dict())
        requirement = await self.repo.create_requirement(create_dto)

        return CreateSearchSeaFclFreightRequirementResponse.model_validate(requirement)

