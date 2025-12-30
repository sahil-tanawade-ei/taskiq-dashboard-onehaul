from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.checkout_enums import CheckoutServiceChargeState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.create_checkout_service_charge import CreateCheckoutServiceCharge
from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.repositories.checkout_service_charge_repository import CheckoutServiceChargeRepository
from app.services.checkouts.schemas.add_charges_to_checkout import AddChargesToCheckoutRequest, \
    AddChargesToCheckoutResponse
from app.services.checkouts.schemas.create_checkout_service_charge import CreateCheckoutServiceChargeRequest


class AddChargesToCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: AddChargesToCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=db_session)
        self.checkout_service_repo = CheckoutServiceChargeRepository(db_session=db_session)

    async def execute(self) -> AddChargesToCheckoutResponse:
        checkout = await self.checkout_repo.find_by("reference_id", self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(
                details={"reference_id": "Checkout with the given reference ID does not exist."}
            )

        for charge in self.request_dto.charges:
            existing_charge = await self.checkout_service_repo.find_multiples(
                filters={
                    "checkout_id": checkout.id,
                    "service_type": charge.service_type,
                    "service_id": charge.service_id,
                    "charge_code": charge.charge_code,
                    "state": CheckoutServiceChargeState.ACTIVE.value,
                }
            )

            if existing_charge:
                raise AppValidationError(
                    details={
                        "charges":
                            [
                                f"Charge with service_type {charge.service_type}"
                                f" and charge_code {charge.charge_code} already exists for this checkout."
                            ]
                    }
                )

            charge.is_deletable = True
            create_dto = CreateCheckoutServiceChargeRequest.model_validate(
                {**charge.to_dict(), "checkout_id": self.request_dto.checkout_id}
            )

            await CreateCheckoutServiceCharge(db_session=self.db_session, request_dto=create_dto).run()

        return AddChargesToCheckoutResponse(
            success=True,
            message="Charges added to checkout successfully."
        )
