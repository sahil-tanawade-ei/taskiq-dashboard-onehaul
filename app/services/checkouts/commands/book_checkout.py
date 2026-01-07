from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.book_sea_fcl_freight_checkout import BookSeaFclFreightCheckout
from app.services.checkouts.models.checkout import Checkout
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.schemas.book_checkout import BookCheckoutRequest, BookCheckoutResponse
from app.services.checkouts.schemas.book_sea_fcl_freight_checkout import (
    BookSeaFclFreightCheckoutRequest,
)


class BookCheckout(AsyncBaseCommand):
    def __init__(self, request: Request, db_session: AsyncSession, request_dto: BookCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.request = request
        self.checkout_repo = CheckoutRepository(db_session=db_session)

    async def execute(self) -> BookCheckoutResponse:
        checkout = await self.checkout_repo.find_by('reference_id', self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(details={'reference_id': "Invalid reference ID provided."})

        if checkout.is_expired():
            raise AppValidationError(details={'reference_id': "The checkout has expired and cannot be booked."})

        await self._book_checkout_and_send_mail(checkout=checkout)
        await self.checkout_repo.mark_checkout_expired(instance=checkout)

        return BookCheckoutResponse(
            reference_id=str(checkout.reference_id),
            success=True,
            message="Booking Request Placed Successfully."
        )

    async def _book_checkout_and_send_mail(self, checkout: Checkout) -> None:
        if checkout.primary_service == ServiceType.SEA_FCL_FREIGHT:
            request_dto = BookSeaFclFreightCheckoutRequest.model_validate(self.request_dto.sea_fcl_freight_attributes)

            return await BookSeaFclFreightCheckout(
                db_session=self.db_session, request_dto=request_dto, request=self.request,
                reference_id=str(checkout.reference_id), service_checkout_id=self.request_dto.service_checkout_id
            ).run()

        raise AppValidationError(details={'service_type': "Unsupported service type for booking."})
