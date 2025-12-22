from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightService


class CheckoutHaulageFclFreightServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=CheckoutHaulageFclFreightService)
