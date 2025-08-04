from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.currencies.repositories.tenant_currency_repository import TenantCurrencyRepository
from app.services.currencies.schemas.create_tenant_currency import (
    CreateTenantCurrencyRequest,
    CreateTenantCurrencyResponse,
)
from app.services.currencies.schemas.tenant_currency import TenantCurrencyCreate


class CreateTenantCurrency(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantCurrencyRequest,
                 db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_currency_repo = TenantCurrencyRepository(db_session=db_session)

    async def execute(self) -> CreateTenantCurrencyResponse:
        tenant_currency_create_dto = TenantCurrencyCreate.model_validate(
            self.request_dto.to_dict()
        )

        tenant_currency = await self.tenant_currency_repo.create_tenant_currency(
            dto=tenant_currency_create_dto
        )

        return CreateTenantCurrencyResponse.model_validate(tenant_currency)
