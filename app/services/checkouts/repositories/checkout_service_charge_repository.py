from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select

from app.constants.enums.checkout_enums import CheckoutServiceChargeState
from app.core.error_handler import AppDatabaseError, AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge
from app.services.checkouts.schemas.checkout_service_charge import (
    CheckoutServiceChargeCreate,
    CheckoutServiceChargeRead,
    CheckoutServiceChargeUpdate,
)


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

    async def mark_charge_as_inactive(self, checkout_id: int, service_charge_id: int) -> None:
        query = select(CheckoutServiceCharge).where(
            CheckoutServiceCharge.checkout_id == checkout_id,
            CheckoutServiceCharge.id == service_charge_id
        )

        service_charge = await self.execute_query(query)

        service_charge = service_charge[0] if service_charge else None

        if not service_charge:
            raise AppValidationError(details={"error": "No service charge found"})

        if not service_charge.is_deletable:
            raise AppValidationError(
                details={"error": "This charge is mandatory and cannot be deactivated or deleted."}
            )

        service_charge.state = CheckoutServiceChargeState.INACTIVE.value

        try:
            await self.add_and_flush(service_charge)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def update_charge(
            self, instance: CheckoutServiceCharge,
            update_data: CheckoutServiceChargeUpdate
    ) -> CheckoutServiceChargeRead:
        for field, value in update_data.to_dict().items():
            setattr(instance, field, value)
        try:
            updated_instance = await self.add_and_flush(instance)
            return CheckoutServiceChargeRead.model_validate(updated_instance)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
