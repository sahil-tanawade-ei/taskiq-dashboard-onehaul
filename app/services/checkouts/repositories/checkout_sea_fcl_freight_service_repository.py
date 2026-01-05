from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_sea_fcl_freight_service import (
    CheckoutSeaFclFreightService,
)
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import (
    CheckoutSeaFclFreightServiceCreate,
    CheckoutSeaFclFreightServiceRead,
)


class CheckoutSeaFclFreightServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=CheckoutSeaFclFreightService)

    async def create(self, create_dto: CheckoutSeaFclFreightServiceCreate) -> CheckoutSeaFclFreightServiceRead:
        try:
            fcl_freight_service = CheckoutSeaFclFreightService(**create_dto.to_dict(exclude=['charges']))

            fcl_freight_service = await self.add_and_flush(fcl_freight_service)
            return CheckoutSeaFclFreightServiceRead.model_validate(fcl_freight_service)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
