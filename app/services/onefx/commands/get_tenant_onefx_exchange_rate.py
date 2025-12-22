import json

from sqlalchemy.future import select

from app.core.redis_cache import redis_cache
from app.extensions.base_command import AsyncBaseCommand
from app.services.onefx.models.tenant_onefx_exchange_rate import TenantOnefxExchangeRate
from app.services.onefx.repositories.tenant_onefx_exchange_rate_repository import (
    TenantOnefxExchangeRateRepository,
)
from app.services.onefx.schemas.get_tenant_onefx_exchange_rate import (
    GetTenantOnefxExchangeRateRequest,
    GetTenantOnefxExchangeRateResponse,
)


class GetTenantOnefxExchangeRate(AsyncBaseCommand):
    CACHE_TTL = 3600

    def __init__(self, db_session, request_dto: GetTenantOnefxExchangeRateRequest):
        super().__init__(db_session=db_session, with_transaction=False, request_dto=request_dto)
        self.exchange_repo = TenantOnefxExchangeRateRepository(db_session=self.db_session)

    def _cache_key(self):
        to_currency = self.request_dto.to_currency or "ALL"

        return (
            f"onefx_rate:"
            f"{self.request_dto.from_currency}:{to_currency}"
        )

    async def execute(self) -> GetTenantOnefxExchangeRateResponse | None:
        cache_key = self._cache_key()
        cached = await redis_cache.get(cache_key)

        if cached:
            return GetTenantOnefxExchangeRateResponse.model_validate(json.loads(cached))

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

        dto = GetTenantOnefxExchangeRateResponse.model_validate(exchange_rate)
        await redis_cache.set(cache_key, dto.model_dump_json(), expire=self.CACHE_TTL)
        return dto
