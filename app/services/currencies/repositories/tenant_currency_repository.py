from typing import cast

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, or_
from sqlalchemy.sql.selectable import Select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.currencies.models.tenant_currency import TenantCurrency
from app.services.currencies.schemas.tenant_currency import TenantCurrencyCreate, TenantCurrencyRead


class TenantCurrencyRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantCurrency)

    async def create_tenant_currency(self, dto: TenantCurrencyCreate) -> TenantCurrencyRead:
        try:
            tenant_currency = TenantCurrency(**dto.to_dict())
            tenant_currency = await self.add_and_flush(tenant_currency)
            return TenantCurrencyRead.model_validate(tenant_currency)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create tenant currency", details={"error": str(e)}) from e

    async def get_existing_utility_currency_ids(self) -> list[int]:
        try:
            query = select(TenantCurrency.utility_currency_id).where(
                TenantCurrency.utility_currency_id.is_not(None)
            )
            result = await self.db_session.execute(query)
            return cast(list[int], result.scalars().all())
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch existing utility currency IDs",
                details={"error": str(e)},
            ) from e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            or_(
                TenantCurrency.name.ilike(f"%{search_query}%"),
                TenantCurrency.alphabetic_code.ilike(f"%{search_query}%")
            )
        )
