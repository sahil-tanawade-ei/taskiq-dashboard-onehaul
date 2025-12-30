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
    SearchSeaFclFreightServiceUpdate,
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

    async def update_service(self,  payload: SearchSeaFclFreightServiceUpdate) -> SearchSeaFclFreightServiceRead:
        try:
            service = await self.find_by_id(payload.id)
            if service is None:
                raise AppDatabaseError(f"SearchSeaFclFreightService with id {payload.id} not found")

            update_data = payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()
            update_data.pop('id', None)

            for key, value in update_data.items():
                if value is not None and hasattr(service, key):
                    setattr(service, key, value)

            await self.update_and_flush(service)

            return SearchSeaFclFreightServiceRead.model_validate(service)

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating service: {e!s}") from e
        except AppDatabaseError:
            raise
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during service update: {e!s}") from e
