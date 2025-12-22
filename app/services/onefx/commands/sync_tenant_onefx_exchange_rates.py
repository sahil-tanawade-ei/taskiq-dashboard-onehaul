from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.currencies.commands.list_currencies import ListCurrencies
from utility_app.services.currencies.schemas.list_currencies import ListCurrenciesRequestDto
from utility_app.services.onefx.commands.get_onefx_exchange_rates import GetOnefxExchangeRates
from utility_app.services.onefx.schemas.get_onefx_exchange_rates import GetOnefxExchangeRatesRequest

from app.constants.enums.global_enums import MaxPageLimit
from app.extensions.base_command import AsyncBaseCommand
from app.services.onefx.commands.create_tenant_onefx_exchange_rate import (
    CreateTenantOnefxExchangeRate,
)
from app.services.onefx.schemas.create_tenant_onefx_exchange_rate import (
    CreateTenantOnefxExchangeRateRequest,
)


class SyncTenantOnefxExchangeRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto=None):
        super().__init__(db_session=db_session, request_dto=request_dto)

    async def execute(self):
        currencies = await self.get_all_currencies()

        for code in currencies:
            rates = await GetOnefxExchangeRates(
                request_dto=GetOnefxExchangeRatesRequest(from_currency=code)
            ).run()

            for rate in rates.rates:
                dto = CreateTenantOnefxExchangeRateRequest.model_validate(
                    {
                        "from_currency": rate.from_currency,
                        "to_currency": rate.to_currency,
                        "rate": rate.rate,
                        "source": "onefx",
                        "utility_onefx_exchange_rate_id": rate.id,
                    }
                )

                await CreateTenantOnefxExchangeRate(
                    request_dto=dto, db_session=self.db_session
                ).run()

    @staticmethod
    async def get_all_currencies():
        dto = ListCurrenciesRequestDto.model_validate(
            {"page_limit": MaxPageLimit.MAX}
        )

        result = await ListCurrencies(request_dto=dto).run()
        data = result.to_dict().get("data") or []

        return [c['alphabetic_code'] for c in data]
