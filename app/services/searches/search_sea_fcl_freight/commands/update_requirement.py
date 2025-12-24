from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_requirement_repository import (
    SearchSeaFclFreightRequirementRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementRead,
    SearchSeaFclFreightRequirementUpdate,
)


class UpdateSearchSeaFclFreightRequirement(AsyncBaseCommand):
    """Update command for SearchSeaFclFreightRequirement."""

    def __init__(self, requirement_id: int, request_dto: SearchSeaFclFreightRequirementUpdate, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.requirement_id = requirement_id
        self.request_dto = request_dto
        self.repo = SearchSeaFclFreightRequirementRepository(db_session=db_session)

    async def execute(self) -> SearchSeaFclFreightRequirementRead:
        update_payload = (
            self.request_dto.model_dump()
            if hasattr(self.request_dto, "model_dump")
            else self.request_dto.dict()
        )

        update_dto = SearchSeaFclFreightRequirementUpdate.model_validate(update_payload)

        requirement = await self.repo.update_requirement(self.requirement_id, update_dto)

        return SearchSeaFclFreightRequirementRead.model_validate(requirement)

