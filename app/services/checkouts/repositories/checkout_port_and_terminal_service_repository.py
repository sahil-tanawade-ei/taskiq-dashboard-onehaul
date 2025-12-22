from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_port_and_terminal_service import CheckoutPortAndTerminalService


class CheckoutPortAndTerminalServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=CheckoutPortAndTerminalService)
