from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository

from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge
from app.services.checkouts.schemas.checkout_service_charge import CheckoutServiceChargeRead, \
    CheckoutServiceChargeCreate


class CheckoutServiceChargeRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=CheckoutServiceCharge)

    async def create(self, create_dto: CheckoutServiceChargeCreate) -> CheckoutServiceChargeRead:
        try:
            service_charge = CheckoutServiceCharge(**create_dto.to_dict())

            service_charge = await self.add_and_flush(service_charge)
            return CheckoutServiceChargeRead.model_validate(service_charge)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
