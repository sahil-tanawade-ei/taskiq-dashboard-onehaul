from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.haulage_fcl_freight.models.search_haulage_fcl_freight_service import (
    SearchHaulageFclFreightService,
)
from app.services.searches.haulage_fcl_freight.schemas.search_haulage_fcl_freight_service_schema import (
    SearchHaulageFclFreightServiceCreate,
    SearchHaulageFclFreightServiceRead,
    SearchHaulageFclFreightServiceUpdate,
)


class SearchHaulageFclFreightServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchHaulageFclFreightService)
        self.db_session = db_session

    async def create_service(self, payload: SearchHaulageFclFreightServiceCreate) -> SearchHaulageFclFreightServiceRead:
        try:
            svc = SearchHaulageFclFreightService(**payload.to_dict())
            await self.add_and_flush(svc)

            return SearchHaulageFclFreightServiceRead.model_validate(svc)

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating haulage freight service: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during haulage freight service creation: {e!s}") from e

    async def update_service(self, service_id: int, payload: SearchHaulageFclFreightServiceUpdate) -> SearchHaulageFclFreightServiceRead:
        try:
            service = await self.find_by_id(service_id)
            if service is None:
                raise AppDatabaseError(f"SearchHaulageFclFreightService with id {service_id} not found")

            update_data = payload.model_dump() if hasattr(payload, 'model_dump') else payload.dict()
            update_data.pop('id', None)

            for key, value in update_data.items():
                if value is not None and hasattr(service, key):
                    setattr(service, key, value)

            await self.update_and_flush(service)

            return SearchHaulageFclFreightServiceRead.model_validate(service)

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating haulage freight service: {e!s}") from e
        except AppDatabaseError:
            raise
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during haulage freight service update: {e!s}") from e
