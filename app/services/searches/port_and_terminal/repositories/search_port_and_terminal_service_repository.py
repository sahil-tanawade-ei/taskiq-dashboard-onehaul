from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.port_and_terminal.models.search_port_and_terminal_service import (
    SearchPortAndTerminalService,
)
from app.services.searches.port_and_terminal.schemas.search_port_and_terminal_service_schema import (
    SearchPortAndTerminalServiceCreate,
    SearchPortAndTerminalServiceRead,
    SearchPortAndTerminalServiceUpdate,
)


class SearchPortAndTerminalServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchPortAndTerminalService)
        self.db_session = db_session

    async def create_service(self,
                             payload: SearchPortAndTerminalServiceCreate) -> SearchPortAndTerminalServiceRead:

        try:
            # Prefer payload.to_dict() (BaseSchema helper), fallback to model_dump or __dict__
            svc = SearchPortAndTerminalService(**payload.to_dict())
            await self.add_and_flush(svc)
            return SearchPortAndTerminalServiceRead.model_validate(svc)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating port/terminal service: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during port/terminal service creation: {e!s}") from e

    async def update_service(self, payload: SearchPortAndTerminalServiceUpdate) -> SearchPortAndTerminalServiceRead:
        try:
            service = await self.find_by_id(payload.id)
            if service is None:
                raise AppDatabaseError(f"SearchPortAndTerminalService with id {payload.id} not found")

            update_data = payload.model_dump() if hasattr(payload, 'model_dump') else payload.dict()
            update_data.pop('id', None)

            for key, value in update_data.items():
                if value is not None and hasattr(service, key):
                    setattr(service, key, value)

            await self.update_and_flush(service)
            return SearchPortAndTerminalServiceRead.model_validate(service)

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating port/terminal service: {e!s}") from e
        except AppDatabaseError:
            raise
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during port/terminal service update: {e!s}") from e
