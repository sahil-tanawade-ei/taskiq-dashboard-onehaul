from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.onefx.commands.sync_onefx_exchange_rates import SyncOnefxExchangeRates
from utility_app.services.onefx.repositories.onefx_exchange_rate_repository import OnefxExchangeRateRepository
from utility_app.services.onefx.schemas.sync_onefx_exchange_rates import SyncOnefxExchangeRatesRequest

from app.extensions.base_command import AsyncBaseCommand
from app.services.onefx.commands.sync_tenant_onefx_exchange_rates import SyncTenantOnefxExchangeRates
from app.services.onefx.schemas.update_onefx_exchange_rates import UpdateOnefxExchangeRatesRequest


class UpdateOnefxExchangeRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateOnefxExchangeRatesRequest):
        super().__init__(db_session=db_session)

    async def execute(self):
        sync_dto = SyncOnefxExchangeRatesRequest.model_validate(
            {"onefx_sources": ["currencybeacon"]}
        )

       # await SyncOnefxExchangeRates(request_dto=sync_dto).run()

        await SyncTenantOnefxExchangeRates(db_session=self.db_session).run()

        return {
            "status": "success",
            "message": "OneFX exchange rates updated successfully."
        }
