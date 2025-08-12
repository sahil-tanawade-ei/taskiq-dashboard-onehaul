from typing import cast

from sqlalchemy import Select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.commodities.schemas.tenant_commodities import (
    TenantCommodityCreate,
    TenantCommodityRead,
)


class TenantCommodityRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantCommodity)

    async def create_tenant_commodity(self, dto: TenantCommodityCreate) -> TenantCommodityRead:
        try:
            tenant_commodity = TenantCommodity(**dto.to_dict())
            tenant_commodity = await self.add_and_flush(tenant_commodity)
            return TenantCommodityRead.model_validate(tenant_commodity)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create tenant commodity", details={"error": str(e)}) from e

    async def get_existing_utility_commodity_ids(self) -> list[int]:
        try:
            query = select(TenantCommodity.utility_commodity_id).where(
                TenantCommodity.utility_commodity_id.is_not(None)
            )
            result = await self.db_session.execute(query)
            return cast(list[int], result.scalars().all())
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch existing utility commodity IDs",
                details={"error": str(e)},
            ) from e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            TenantCommodity.description.ilike(f"%{search_query}%")
        )

    @staticmethod
    def apply_group_type_filter(query: Select, group_type: str | None) -> Select:
        if not group_type:
            return query

        filters = {
            "chapter": [
                TenantCommodity.chapter.is_not(None),
                TenantCommodity.heading.is_(None),
                TenantCommodity.sub_heading.is_(None)
            ],
            "heading": [
                TenantCommodity.chapter.is_not(None),
                TenantCommodity.heading.is_not(None),
                TenantCommodity.sub_heading.is_(None)
            ],
            "sub_heading": [
                TenantCommodity.chapter.is_not(None),
                TenantCommodity.heading.is_not(None),
                TenantCommodity.sub_heading.is_not(None)
            ]
        }

        if group_type in filters:
            return query.where(*filters[group_type])

        return query
