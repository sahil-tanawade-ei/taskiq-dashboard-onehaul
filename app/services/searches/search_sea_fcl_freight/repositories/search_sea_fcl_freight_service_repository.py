from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import (
    SearchSeaFclFreightService,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import (
    SearchSeaFclFreightServiceCreate,
    SearchSeaFclFreightServiceRead,
)


class SearchSeaFclFreightServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchSeaFclFreightService)
        self.db_session = db_session

    async def create_service(self, payload: SearchSeaFclFreightServiceCreate) -> SearchSeaFclFreightServiceRead:
        try:
            svc = SearchSeaFclFreightService(**payload.to_dict())

            await self.add_and_flush(svc)
            return SearchSeaFclFreightServiceRead.model_validate(svc)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating service: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during service creation: {e!s}") from e
