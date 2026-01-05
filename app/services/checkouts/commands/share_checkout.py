from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.share_sea_fcl_freight_checkout import (
    ShareSeaFclFreightCheckout,
)
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.schemas.checkout import CheckoutUpdate
from app.services.checkouts.schemas.share_checkout import (
    ShareCheckoutRequest,
    ShareCheckoutResponse,
)


class ShareCheckout(AsyncBaseCommand):
    def __init__(self, request: Request, db_session: AsyncSession, request_dto: ShareCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=db_session)
        self.request = request

    async def execute(self) -> ShareCheckoutResponse | None:
        checkout = await  self.checkout_repo.find_by("reference_id", self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(details={"reference_id": "Checkout with the given reference ID does not exist."})

        if checkout.is_expired():
            raise AppValidationError(details={"reference_id": "The checkout has expired and cannot be shared."})

        await self._update_checkout(checkout)

        if checkout.primary_service == ServiceType.SEA_FCL_FREIGHT.value:
            share_command = ShareSeaFclFreightCheckout(
                db_session=self.db_session,
                request_dto=self.request_dto,
                request=self.request
            )

            await share_command.run()
            await self.checkout_repo.mark_checkout_shared(checkout)

            return ShareCheckoutResponse(message="Checkout shared successfully.", success=True)
        else:
            raise AppValidationError(details={"primary_service": "Sharing not implemented for this service type."})

    async def _update_checkout(self, checkout):
        update_dto = CheckoutUpdate.model_validate(self.request_dto)

        checkout = await self.checkout_repo.update_checkout(instance=checkout, update_dto=update_dto)

        return checkout
