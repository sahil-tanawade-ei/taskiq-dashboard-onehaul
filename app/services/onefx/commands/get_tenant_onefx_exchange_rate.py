from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.onefx.models.tenant_onefx_exchange_rate import TenantOnefxExchangeRate
from app.services.onefx.repositories.tenant_onefx_exchange_rate_repository import TenantOnefxExchangeRateRepository
from app.services.onefx.schemas.get_tenant_onefx_exchange_rate import GetTenantOnefxExchangeRateResponse, \
    GetTenantOnefxExchangeRateRequest


class GetTenantOnefxExchangeRate(AsyncBaseCommand):
    def __init__(self, db_session, request_dto: GetTenantOnefxExchangeRateRequest):
        super().__init__(db_session=db_session, with_transaction=False, request_dto=request_dto)
        self.exchange_repo = TenantOnefxExchangeRateRepository(db_session=self.db_session)

    async def execute(self) -> GetTenantOnefxExchangeRateResponse | None:
        query = select(TenantOnefxExchangeRate).where(
            TenantOnefxExchangeRate.from_currency == self.request_dto.from_currency
        )

        if self.request_dto.to_currency is not None:
            query = query.where(
                TenantOnefxExchangeRate.to_currency == self.request_dto.to_currency
            )

        result = await self.exchange_repo.execute_query(query)

        exchange_rate = result[0] if result else None

        if exchange_rate is None:
            return None
        return GetTenantOnefxExchangeRateResponse.model_validate(exchange_rate)
