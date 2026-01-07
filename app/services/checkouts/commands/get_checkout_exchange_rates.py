from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.models.checkout import Checkout
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.schemas.get_checkout_exchange_rates import GetCheckoutExchangeRatesRequest, \
    GetCheckoutExchangeRatesResponse
from app.services.onefx.commands.get_tenant_onefx_exchange_rate import GetTenantOnefxExchangeRate
from app.services.onefx.schemas.get_tenant_onefx_exchange_rate import GetTenantOnefxExchangeRateRequest


class GetCheckoutExchangeRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetCheckoutExchangeRatesRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=self.db_session)

    async def execute(self) -> GetCheckoutExchangeRatesResponse:
        checkout_query = select(Checkout).options(selectinload(Checkout.charges)).where(
            Checkout.reference_id == self.request_dto.reference_id
        )

        checkouts = await self.checkout_repo.execute_query(checkout_query)

        checkout = checkouts[0] if checkouts else None

        if not checkout:
            raise AppValidationError(details={'reference_id': "Checkout not found."})

        unique_currencies = set()
        for charge in checkout.charges:
            unique_currencies.add(charge.currency)

        checkout_currency = checkout.currency

        responses = []

        for currency in unique_currencies:
            exchange_rate_dto = GetTenantOnefxExchangeRateRequest.model_validate(
                {
                    "from_currency": currency,
                    "to_currency": checkout_currency,
                    "source": "onefx"
                }
            )

            exchange_rate = await GetTenantOnefxExchangeRate(
                db_session=self.db_session, request_dto=exchange_rate_dto
            ).run()

            responses.append(exchange_rate.to_dict())
        return GetCheckoutExchangeRatesResponse(exchange_rates=responses)
