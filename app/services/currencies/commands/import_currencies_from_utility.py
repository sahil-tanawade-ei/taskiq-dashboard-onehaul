from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.currencies.commands.list_currencies import ListCurrencies
from utility_app.services.currencies.schemas.list_currencies import ListCurrenciesRequestDto, ListCurrenciesResponseDto

from app.constants.enums.global_enums import MaxPageLimit
from app.db.transaction import transaction
from app.extensions.base_command import BaseCommand
from app.services.currencies.commands.create_tenant_currency import CreateTenantCurrency
from app.services.currencies.repositories.tenant_currency_repository import TenantCurrencyRepository
from app.services.currencies.schemas.create_tenant_currency import CreateTenantCurrencyRequest
from app.services.currencies.schemas.import_currencies_from_utility import ImportCurrenciesFromUtilityResponse


class ImportCurrenciesFromUtility(BaseCommand):
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.tenant_currency_repo = TenantCurrencyRepository(db_session)

    async def execute(self) -> ImportCurrenciesFromUtilityResponse:
        async with transaction(self.db_session):
            existing_utility_currency_ids = await self.tenant_currency_repo.get_existing_utility_currency_ids()

            utility_currencies = await self._get_utility_currencies(existing_utility_currency_ids)

            return await self._import_utility_currencies(utility_currencies)

    @staticmethod
    async def _get_utility_currencies(utility_currency_ids: list[int]) -> list[dict[str, Any]]:
        list_currency_dto = ListCurrenciesRequestDto.model_validate(
            {
                "filters": {"except_ids": utility_currency_ids},
                "page_limit": MaxPageLimit.MAX
            }
        )

        utility_currencies = await ListCurrencies(request_dto=list_currency_dto).run()
        utility_currencies = utility_currencies.model_dump(exclude_none=True)

        return utility_currencies["data"] or []

    async def _import_utility_currencies(self, currencies: list[dict[str, Any]]) -> ImportCurrenciesFromUtilityResponse:
        for currency in currencies:
            currency["utility_currency_id"] = currency["id"]
            dto = CreateTenantCurrencyRequest.model_validate(currency)
            await CreateTenantCurrency(request_dto=dto, db_session=self.db_session).execute()

        return ImportCurrenciesFromUtilityResponse(
            success=True,
            message="Utility currencies imported successfully.",
            imported_currencies_count=len(currencies)
        )
