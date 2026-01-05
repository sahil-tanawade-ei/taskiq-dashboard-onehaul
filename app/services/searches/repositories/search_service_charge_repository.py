from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.models.search_service_charge import SearchServicesCharge
from app.services.searches.schemas.search_service_charge_schema import (
    SearchServicesChargeCreate,
    SearchServicesChargeRead,
)


class SearchServiceChargeRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchServicesCharge)
        self.db_session = db_session

    async def create_charge(self, payload: SearchServicesChargeCreate) -> SearchServicesChargeRead:
        """Create a new SearchServicesCharge from the provided payload.

        Returns a read DTO (SearchServicesChargeRead) on success. Raises AppDatabaseError on failure.
        """
        try:
            charge = SearchServicesCharge(**payload.to_dict())

            await self.add_and_flush(charge)
            return SearchServicesChargeRead(**charge.to_dict())

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating search service charge: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during search service charge creation: {e!s}") from e
