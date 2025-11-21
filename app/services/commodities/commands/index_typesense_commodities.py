from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from utility_app.services.commodities.helper.bulk_index_commodities import bulk_index_commodities
from app.services.commodities.repositories.tenant_commodity_repository import TenantCommodityRepository
from app.core.request_context import get_context_headers
from app.constants.enums.commodity_enums import TenantCommodityState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.models.tenant_commodity import TenantCommodity


class IndexTypesenseCommodities(AsyncBaseCommand):

    def __init__(self, db_session: AsyncSession, commodity_id: int = None):
        super().__init__(db_session)
        self.commodity_repo = TenantCommodityRepository(db_session=db_session)
        self.commodity_id = commodity_id

    async def execute(self) -> None:
        base_condition = [TenantCommodity.state == TenantCommodityState.ACTIVE.value]

        if self.commodity_id:
            base_condition.append(TenantCommodity.id == self.commodity_id)
            
        query = select(TenantCommodity).where(*base_condition)
        commodities = await self.commodity_repo.execute_query(query=query)
        context_headers = get_context_headers()
        if context_headers:
            oh_tenant_id = context_headers.get("x-tenant-oh-id")
        try:
            result = bulk_index_commodities(commodities,oh_tenant_id)
            breakpoint()
        except Exception:
            raise AppValidationError("Failed to index charge codes to Typesense")
        return None
