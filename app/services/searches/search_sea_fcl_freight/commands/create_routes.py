from collections.abc import Mapping
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_route_repository import (
    SearchSeaFclFreightRouteRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.create_sea_fcl_freight_routes_schema import \
    CreateSeaFclFreightRoutesResponse, CreateSeaFclFreightRoutesRequest
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesCreate,
    SearchSeaFclFreightRoutesRead,
)


class CreateSearchSeaFclFreightRoutes(AsyncBaseCommand):

    def __init__(self, request_dto: CreateSeaFclFreightRoutesRequest | Mapping, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchSeaFclFreightRouteRepository(db_session=db_session)

    async def execute(self) -> CreateSeaFclFreightRoutesResponse:
        create_dto = SearchSeaFclFreightRoutesCreate(**self.request_dto.to_dict())

        route = await self.repo.create(create_dto)

        return CreateSeaFclFreightRoutesResponse.model_validate(route)
