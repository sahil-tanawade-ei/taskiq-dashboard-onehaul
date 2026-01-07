from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.checkout_enums import CheckoutState, CheckoutType
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout import Checkout
from app.services.checkouts.schemas.checkout import CheckoutCreate, CheckoutRead, CheckoutUpdate


class CheckoutRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=Checkout)

    async def create(self, create_dto: CheckoutCreate) -> CheckoutRead:
        try:
            checkout = Checkout(**create_dto.to_dict(mode='python'))
            checkout = await self.add_and_flush(checkout)
            return CheckoutRead.model_validate(checkout)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def update_checkout(self, instance, update_dto: CheckoutUpdate) -> CheckoutRead:
        try:
            for field, value in update_dto.to_dict(mode='python', exclude_unset=True).items():
                setattr(instance, field, value)
            checkout = await self.add_and_flush(instance)
            return CheckoutRead.model_validate(checkout)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def mark_checkout_shared(self, instance) -> CheckoutRead:
        try:
            instance.is_shared = True
            checkout = await self.add_and_flush(instance)
            return CheckoutRead.model_validate(checkout)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def mark_checkout_expired(self, instance: Checkout) -> CheckoutRead:
        if instance.checkout_type == CheckoutType.MULTI.value:
            return CheckoutRead.model_validate(instance)
        try:
            instance.state = CheckoutState.EXPIRED.value
            checkout = await self.add_and_flush(instance)
            return CheckoutRead.model_validate(checkout)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
