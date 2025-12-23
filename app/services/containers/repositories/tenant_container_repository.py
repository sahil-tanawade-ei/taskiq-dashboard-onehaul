from typing import cast

from sqlalchemy import Select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.containers.models.tenant_container import TenantContainer
from app.services.containers.schemas.tenant_container import (
    TenantContainerCreate,
    TenantContainerRead,
)


class TenantContainerRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantContainer)

    async def create_tenant_container(self, dto: TenantContainerCreate) -> TenantContainerRead:
        try:
            tenant_container = TenantContainer(**dto.to_dict())
            tenant_container = await self.add_and_flush(tenant_container)
            return TenantContainerRead.model_validate(tenant_container)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create tenant container", details={"error": str(e)}) from e

    async def get_existing_utility_container_ids(self) -> list[int]:
        try:
            query = select(TenantContainer.utility_container_id).where(
                TenantContainer.utility_container_id.is_not(None)
            )
            result = await self.db_session.execute(query)
            return cast(list[int], result.scalars().all())
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch existing utility container IDs",
                details={"error": str(e)},
            ) from e

    async def get_distinct_container_types(self) -> list[str]:
        try:
            query = select(TenantContainer.container_type).distinct()
            result = await self.db_session.execute(query)
            return cast(list[str], result.scalars().all())
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch distinct container types",
                details={"error": str(e)},
            ) from e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_query = search_query.lower()
        return query.where(
            TenantContainer.name.ilike(f"%{search_query}%") |
            TenantContainer.container_type.ilike(f"%{search_query}%") |
            TenantContainer.default_short_code.ilike(f"%{search_query}%") |
            TenantContainer.iso_code.ilike(f"%{search_query}%")
        )
