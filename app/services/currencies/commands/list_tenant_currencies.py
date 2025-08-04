from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.currencies.models.tenant_currency import TenantCurrency
from app.services.currencies.repositories.tenant_currency_repository import TenantCurrencyRepository
from app.services.currencies.schemas.list_tenant_currencies import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantCurrenciesRequestDto,
    ListTenantCurrenciesResponseDto,
)
from app.services.currencies.schemas.tenant_currency import ListTenantCurrencyRead


class ListTenantCurrencies(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantCurrenciesRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tenant_currency_repo = TenantCurrencyRepository(db_session=db_session)

    async def execute(self) -> ListTenantCurrenciesResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantCurrency)

        query = self.tenant_currency_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_currency_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_currency_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.tenant_currency_repo.apply_sorting(query, sort_by, sort_order)

        tenant_currencies = await self.tenant_currency_repo.execute_query(query=query)

        return ListTenantCurrenciesResponseDto(
            data=[ListTenantCurrencyRead.model_validate(currency) for currency in tenant_currencies],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
