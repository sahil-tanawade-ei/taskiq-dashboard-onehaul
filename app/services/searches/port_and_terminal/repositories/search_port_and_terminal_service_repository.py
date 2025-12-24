from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.port_and_terminal.models.search_port_and_terminal_service import (
    SearchPortAndTerminalChargesService,
)
from app.services.searches.port_and_terminal.schemas.search_port_and_terminal_service_schema import (
    SearchPortAndTerminalChargesServiceCreate,
    SearchPortAndTerminalChargesServiceRead,
)


class SearchPortAndTerminalChargesServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchPortAndTerminalChargesService)
        self.db_session = db_session

    async def create_service(self,
                             payload: SearchPortAndTerminalChargesServiceCreate) -> SearchPortAndTerminalChargesServiceRead:

        try:
            # Prefer payload.to_dict() (BaseSchema helper), fallback to model_dump or __dict__
            svc = SearchPortAndTerminalChargesService(**payload.to_dict())
            await self.add_and_flush(svc)
            return SearchPortAndTerminalChargesServiceRead.model_validate(svc)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating port/terminal service: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during port/terminal service creation: {e!s}") from e
