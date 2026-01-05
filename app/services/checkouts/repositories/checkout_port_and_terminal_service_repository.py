from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalService,
)
from app.services.checkouts.schemas.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalServiceCreate,
    CheckoutPortAndTerminalServiceRead,
)


class CheckoutPortAndTerminalServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=CheckoutPortAndTerminalService)

    async def create(self, create_dto: CheckoutPortAndTerminalServiceCreate) -> CheckoutPortAndTerminalServiceRead:

        try:
            port_and_terminal_service = CheckoutPortAndTerminalService(**create_dto.to_dict(exclude=['charges']))

            port_and_terminal_service = await self.add_and_flush(port_and_terminal_service)

            return CheckoutPortAndTerminalServiceRead.model_validate(port_and_terminal_service)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
