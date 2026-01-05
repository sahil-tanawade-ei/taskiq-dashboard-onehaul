from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.repositories.checkout_service_charge_repository import (
    CheckoutServiceChargeRepository,
)
from app.services.checkouts.schemas.checkout_service_charge import CheckoutServiceChargeCreate
from app.services.checkouts.schemas.create_checkout_service_charge import (
    CreateCheckoutServiceChargeRequest,
    CreateCheckoutServiceChargeResponse,
)


class CreateCheckoutServiceCharge(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateCheckoutServiceChargeRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_service_charge_repo = CheckoutServiceChargeRepository(db_session=db_session)

    async def execute(self) -> CreateCheckoutServiceChargeResponse:
        create_dto = CheckoutServiceChargeCreate.model_validate(self.request_dto)

        created_service_charge = await self.checkout_service_charge_repo.create(create_dto=create_dto)

        return CreateCheckoutServiceChargeResponse(
            checkout_service_charge_id=created_service_charge.id
        )
