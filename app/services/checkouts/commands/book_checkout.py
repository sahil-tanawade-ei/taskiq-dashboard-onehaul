from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.book_sea_fcl_freight_checkout import BookSeaFclFreightCheckout
from app.services.checkouts.models.checkout import Checkout
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.schemas.book_checkout import BookCheckoutRequest, BookCheckoutResponse
from app.services.checkouts.schemas.book_sea_fcl_freight_checkout import BookSeaFclFreightCheckoutRequest
from app.services.checkouts.schemas.checkout import CheckoutUpdate


class BookCheckout(AsyncBaseCommand):
    def __init__(self, request: Request, db_session: AsyncSession, request_dto: BookCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.request = request
        self.checkout_repo = CheckoutRepository(db_session=db_session)

    async def execute(self) -> BookCheckoutResponse:
        checkout = await self.checkout_repo.find_by('reference_id', self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(details={'reference_id': "Invalid reference ID provided."})

        await self._update_checkout_attributes(checkout=checkout)
        await self._update_checkout_commodities(checkout=checkout)
        await self._book_checkout_and_send_mail(checkout=checkout)

        return BookCheckoutResponse(
            reference_id=str(checkout.reference_id),
            success=True,
            message="Booking Request Placed Successfully."
        )

    async def _update_checkout_attributes(self, checkout) -> None:
        update_checkout_dto = CheckoutUpdate.model_validate(
            self.request_dto.to_dict(
                exclude=['reference_id', 'mail_attributes', 'container_commodity_mappings'], mode='python')
        )

        await self.checkout_repo.update_checkout(instance=checkout, update_dto=update_checkout_dto)

    async def _update_checkout_commodities(self, checkout) -> None:
        from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_commodity_repository import (
            CheckoutSeaFclFreightServiceCommodityRepository,
        )

        commodity_repo = CheckoutSeaFclFreightServiceCommodityRepository(db_session=self.db_session)

        await commodity_repo.deactivate_all_checkout_commodities(checkout_instance=checkout)

        for commodity_mapping in self.request_dto.container_commodity_mappings:
            create_commodity_dto = commodity_mapping.model_copy(
                update={'checkout_id': checkout.id}
            )
            await commodity_repo.create(create_dto=create_commodity_dto)

    async def _book_checkout_and_send_mail(self, checkout: Checkout) -> None:
        if checkout.primary_service == ServiceType.SEA_FCL_FREIGHT:
            request_dto = BookSeaFclFreightCheckoutRequest(
                reference_id=str(checkout.reference_id),
                mail_attributes=self.request_dto.mail_attributes
            )

            return await BookSeaFclFreightCheckout(
                db_session=self.db_session, request_dto=request_dto, request=self.request
            ).run()

        raise AppValidationError(details={'service_type': "Unsupported service type for booking."})
