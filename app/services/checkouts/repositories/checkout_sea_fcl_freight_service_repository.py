from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository

from app.services.checkouts.models.checkout_sea_fcl_freight_service import CheckoutSeaFclFreightService


class CheckoutSeaFclFreightServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=CheckoutSeaFclFreightService)
