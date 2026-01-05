from collections.abc import Mapping

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_service_repository import (
    SearchSeaFclFreightServiceRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import (
    SearchSeaFclFreightServiceCreate,
    SearchSeaFclFreightServiceRead,
)


class CreateSearchSeaFclFreightService(AsyncBaseCommand):
    """Command to create a SearchSeaFclFreightService."""

    def __init__(self, request_dto: SearchSeaFclFreightServiceCreate | Mapping, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchSeaFclFreightServiceRepository(db_session=db_session)

    async def execute(self) -> SearchSeaFclFreightServiceRead:
        create_dto = SearchSeaFclFreightServiceCreate(**self.request_dto.to_dict())

        svc = await self.repo.create_service(create_dto)

        return SearchSeaFclFreightServiceRead.model_validate(svc)
