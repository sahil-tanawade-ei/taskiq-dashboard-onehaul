from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.update_checkout_sea_fcl_freight_margin import (
    UpdateCheckoutSeaFclFreightMargin,
)
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.schemas.update_checkout_margin import (
    UpdateCheckoutMarginRequest,
    UpdateCheckoutMarginResponse,
)
from app.services.checkouts.schemas.update_checkout_sea_fcl_freight_margin import (
    UpdateCheckoutSeaFclFreightMarginRequest,
)


class UpdateCheckoutMargin(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateCheckoutMarginRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=db_session)

    async def execute(self) -> UpdateCheckoutMarginResponse:
        checkout = await self.checkout_repo.find_by('reference_id', self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(details={"reference_id": "Checkout not found."})

        if checkout.is_expired() or checkout.is_shared:
            raise AppValidationError(
                details={"reference_id": "Cannot update margin for expired or shared checkouts."}
            )

        if checkout.primary_service == ServiceType.SEA_FCL_FREIGHT.value:
            if self.request_dto.sea_fcl_freight_margin is None:
                raise AppValidationError(
                    details={"sea_fcl_freight_margin": "This field is required for SEA_FCL_FREIGHT service."}
                )

            update_dto = UpdateCheckoutSeaFclFreightMarginRequest.model_validate(
                self.request_dto.sea_fcl_freight_margin)

            command = UpdateCheckoutSeaFclFreightMargin(
                db_session=self.db_session, request_dto=update_dto, reference_id=str(self.request_dto.reference_id)
            )

            await command.run()

        return UpdateCheckoutMarginResponse(reference_id=self.request_dto.reference_id)
