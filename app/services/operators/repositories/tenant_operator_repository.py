from typing import cast

from sqlalchemy import Select, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.operators.models.tenant_operator import TenantOperator
from app.services.operators.schemas.tenant_operator import TenantOperatorCreate, TenantOperatorRead


class TenantOperatorRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantOperator)

    async def create_tenant_operator(self, dto: TenantOperatorCreate) -> TenantOperatorRead:
        try:
            tenant_operator = TenantOperator(**dto.to_dict())
            tenant_operator = await self.add_and_flush(tenant_operator)
            return TenantOperatorRead.model_validate(tenant_operator)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create tenant operator", details={"error": str(e)}) from e

    async def get_existing_utility_operator_ids(self) -> list[int]:
        try:
            query = select(TenantOperator.utility_operator_id).where(
                TenantOperator.utility_operator_id.is_not(None)
            )
            result = await self.db_session.execute(query)
            return cast(list[int], result.scalars().all())
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch existing utility operator IDs",
                details={"error": str(e)},
            ) from e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_query = search_query.lower()
        return query.where(
            or_(
                TenantOperator.name.ilike(f"%{search_query}%"),
                TenantOperator.abbreviation.ilike(f"%{search_query}%")
            )
        )
