from typing import Any
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_route import SearchSeaFclFreightRoute

from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesCreate,
    SearchSeaFclFreightRoutesRead,
)


class SearchSeaFclFreightRouteRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchSeaFclFreightRoute)
        self.db_session = db_session

    async def create(self, payload: Any) -> SearchSeaFclFreightRoutesRead:
        try:

            data = SearchSeaFclFreightRoute(**payload.to_dict())
            await self.add_and_flush(data)
            return SearchSeaFclFreightRoutesRead.model_validate(data)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating search sea fcl freight route: {e!s}") from e
        except AppDatabaseError:
            raise
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during search sea fcl freight route creation: {e!s}") from e
