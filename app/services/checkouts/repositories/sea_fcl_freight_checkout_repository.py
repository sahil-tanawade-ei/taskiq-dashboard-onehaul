from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.sea_fcl_freight_checkout import SeaFclFreightCheckout
from app.services.checkouts.schemas.sea_fcl_freight_checkout import (
    SeaFclFreightCheckoutCreate,
    SeaFclFreightCheckoutRead,
    SeaFclFreightCheckoutUpdate,
)


class SeaFclFreightCheckoutRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=SeaFclFreightCheckout)

    async def create(self, create_dto: SeaFclFreightCheckoutCreate) -> SeaFclFreightCheckoutRead:
        try:
            sea_fcl_freight_checkout = SeaFclFreightCheckout(**create_dto.to_dict(mode='python'))
            sea_fcl_freight_checkout = await self.add_and_flush(sea_fcl_freight_checkout)
            return SeaFclFreightCheckoutRead.model_validate(sea_fcl_freight_checkout)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def mark_as_booked(
            self,
            sea_fcl_freight_checkout_id: int | None = None,
            instance: SeaFclFreightCheckout | None = None,
    ) -> SeaFclFreightCheckoutRead:
        try:
            if not instance:
                if not sea_fcl_freight_checkout_id:
                    raise AppDatabaseError(details={"error": "Target record identifier missing."})

                instance = await self.find_by('id', sea_fcl_freight_checkout_id)

            if not instance:
                raise AppDatabaseError(details={"error": "Sea FCL Freight Checkout not found."})

            if getattr(instance, 'is_booked', False):
                return SeaFclFreightCheckoutRead.model_validate(instance)

            instance.is_booked = True
            await self.update_and_flush(instance)

            return SeaFclFreightCheckoutRead.model_validate(instance)

        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": "Database synchronization failed."}) from e

    async def update_sea_fcl_freight_checkout(
            self,
            instance: SeaFclFreightCheckout,
            update_dto: SeaFclFreightCheckoutUpdate
    ):
        try:
            if not instance:
                raise AppDatabaseError(details={"error": "Target record identifier missing."})
            for field, value in update_dto.model_dump(exclude_unset=True).items():
                setattr(instance, field, value)
            await self.update_and_flush(instance)
            return SeaFclFreightCheckoutRead.model_validate(instance)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
