from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.repositories.checkout_service_charge_repository import (
    CheckoutServiceChargeRepository,
)
from app.services.checkouts.schemas.update_checkout_service_charge import (
    UpdateCheckoutServiceChargeRequest,
    UpdateCheckoutServiceChargeResponse,
)


class UpdateCheckoutServiceCharge(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateCheckoutServiceChargeRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.service_repo = CheckoutServiceChargeRepository(db_session=db_session)
        self.checkout_repo = CheckoutRepository(db_session=db_session)

    async def execute(self) -> UpdateCheckoutServiceChargeResponse:
        service_charge = await self.service_repo.find_by_id(self.request_dto.id)

        if not service_charge:
            raise AppDatabaseError(details={"error": "Checkout service charge not found"})

        checkout = await self.checkout_repo.find_by_id(service_charge.checkout_id)

        if checkout.is_expired():
            raise AppDatabaseError(
                details={"error": "Service charges of an expired checkout cannot be updated."}
            )

        demand_margin_currency = (
                self.request_dto.demand_margin_currency
                or service_charge.demand_margin_currency or service_charge.currency
        )

        self.request_dto.demand_margin_currency = demand_margin_currency

        updated_service_charge = await self.service_repo.update_charge(
            instance=service_charge,
            update_data=self.request_dto
        )

        return UpdateCheckoutServiceChargeResponse(id=updated_service_charge.id)
