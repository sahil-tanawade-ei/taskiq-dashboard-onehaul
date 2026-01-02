from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.sea_fcl_freight_checkout import SeaFclFreightCheckout
from app.services.checkouts.schemas.sea_fcl_freight_checkout import SeaFclFreightCheckoutCreate, \
    SeaFclFreightCheckoutRead


class SeaFclFreightCheckoutRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=SeaFclFreightCheckout)

    async def create(self, create_dto: SeaFclFreightCheckoutCreate) -> SeaFclFreightCheckoutRead:
        try:
            sea_fcl_freight_checkout = SeaFclFreightCheckout(**create_dto.to_dict())
            sea_fcl_freight_checkout = await self.add_and_flush(sea_fcl_freight_checkout)
            return SeaFclFreightCheckoutRead.model_validate(sea_fcl_freight_checkout)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
