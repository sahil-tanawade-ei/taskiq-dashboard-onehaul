from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_entity_branch import TenantEntityBranch
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.services.tenant.schemas.list_tenant_entity_branches_schema import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantEntityBranchesRequest,
    ListTenantEntityBranchesResponse,
)


class ListTenantEntityBranches(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantEntityBranchesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)

    async def execute(self) -> ListTenantEntityBranchesResponse:

        query = select(TenantEntityBranch)

        if self.request_dto.filters:
            query = self.tenant_entity_branch_repo.apply_direct_filter(
                query=query,
                filters=self.request_dto.filters,
                allowed_fields=DirectFilterFields.model_fields.keys()
            )

            query = self.tenant_entity_branch_repo.apply_indirect_filter(
                query=query,
                filters=self.request_dto.filters,
                allowed_fields=IndirectFilterFields.model_fields.keys()
            )

        total_count = await self.tenant_entity_branch_repo.find_total_count_by_query(query=query)

        query = self.tenant_entity_branch_repo.apply_sorting(
            query,
            self.request_dto.sort_by,
            self.request_dto.sort_order
        )

        tenant_entity_branches = await self.tenant_entity_branch_repo.execute_query(query=query)
        return ListTenantEntityBranchesResponse(
            data=tenant_entity_branches,
            total_count=total_count,
            total_pages= ((total_count + self.request_dto.page_limit - 1) // self.request_dto.page_limit),
            page=self.request_dto.page,
            page_limit=self.request_dto.page_limit
        )
