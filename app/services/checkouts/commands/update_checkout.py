from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.schemas.update_checkout import (
    UpdateCheckoutRequest,
    UpdateCheckoutResponse,
)


class UpdateCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=db_session)

    async def execute(self) -> UpdateCheckoutResponse:
        checkout = await self.checkout_repo.find_by("reference_id", self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(details={"reference_id": "Checkout with given reference_id does not exist."})

        if checkout.is_expired():
            raise AppValidationError(
                details={"reference_id": "An expired checkout cannot be updated."}
            )

        update_dto = UpdateCheckoutRequest.model_validate(self.request_dto)

        updated_checkout = await self.checkout_repo.update_checkout(instance=checkout, update_dto=update_dto)

        return UpdateCheckoutResponse(reference_id=str(updated_checkout.reference_id))
