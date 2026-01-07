from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.repositories.checkout_service_charge_repository import (
    CheckoutServiceChargeRepository,
)
from app.services.checkouts.schemas.remove_charges_from_checkout import (
    RemoveChargesFromCheckoutRequest,
    RemoveChargesFromCheckoutResponse,
)


class RemoveChargesFromCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: RemoveChargesFromCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=db_session)
        self.service_charge_repo = CheckoutServiceChargeRepository(db_session=db_session)

    async def execute(self) -> RemoveChargesFromCheckoutResponse:
        checkout = await self.checkout_repo.find_by("reference_id", self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(details={"reference_id": "Checkout with the given reference ID does not exist."})

        if checkout.is_expired() or checkout.is_shared:
            raise AppValidationError(
                details={"reference_id": "Cannot remove charges from expired or shared checkouts."}
            )

        for charge_id in self.request_dto.service_charge_ids:
            await self.service_charge_repo.mark_charge_as_inactive(
                checkout_id=checkout.id,
                service_charge_id=charge_id
            )

        return RemoveChargesFromCheckoutResponse(success=True)
