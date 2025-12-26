from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.onefx.repositories.tenant_onefx_exchange_rate_repository import (
    TenantOnefxExchangeRateRepository,
)
from app.services.onefx.schemas.create_tenant_onefx_exchange_rate import (
    CreateTenantOnefxExchangeRateRequest,
    CreateTenantOnefxExchangeRateResponse,
)
from app.services.onefx.schemas.tenant_onefx_exchange_rate import TenantOnefxExchangeRateCreate


class CreateTenantOnefxExchangeRate(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantOnefxExchangeRateRequest, db_session: AsyncSession):
        super().__init__(request_dto=request_dto, db_session=db_session)
        self.exchange_rate_repo = TenantOnefxExchangeRateRepository(db_session=self.db_session)

    async def execute(self) -> CreateTenantOnefxExchangeRateResponse:
        create_dto = TenantOnefxExchangeRateCreate.model_validate(self.request_dto)

        exchange_rate = await self.exchange_rate_repo.create(create_dto=create_dto)

        return CreateTenantOnefxExchangeRateResponse.model_validate(exchange_rate)
