from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.models.search import Search
from app.services.searches.schemas.search_schema import SearchCreate, SearchUpdate, SearchRead


class SearchRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=Search)
        self.db_session = db_session

    async def create_search(self, payload: SearchCreate) -> SearchRead:
        try:
            data = payload.to_dict()
            search = Search(**data)

            await self.add_and_flush(search)
            return SearchRead(**search.to_dict())

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating search: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during search creation: {e!s}") from e

    async def update_search(self, search_id: int, payload: SearchUpdate) -> Search:
        """Find the Search by id, then update fields provided in payload (exclude id).

        Only non-None values from the payload are applied.
        """
        try:
            # locate the search object
            search = await self.find_by_id(search_id)
            if search is None:
                raise AppDatabaseError(f"Search with id {search_id} not found")

            update_data = payload.to_dict()
            # Ensure 'id' is not updated even if present in payload dict
            update_data.pop('id', None)

            # Apply only provided/non-None fields
            for key, value in update_data.items():
                if value is not None:
                    setattr(search, key, value)

            await self.update_and_flush(search)
            return search

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating search: {e!s}") from e
        except AppDatabaseError:
            raise
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during search update: {e!s}") from e
