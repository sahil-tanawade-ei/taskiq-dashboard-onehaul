from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.services.tenant.schemas.list_tenant_entity_branches_schema import (
    ListTenantEntityBranchesRequest,
    ListTenantEntityBranchesResponse,
)


class ListTenantEntityBranches(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantEntityBranchesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)

    async def execute(self) -> ListTenantEntityBranchesResponse:
        query = self.tenant_entity_branch_repo.get_base_query()

        if self.request_dto.filters:
            query = self.tenant_entity_branch_repo.apply_direct_filter(
                query=query,
                filters=self.request_dto.filters
            )

            query = self.tenant_entity_branch_repo.apply_indirect_filter(
                query=query,
                filters=self.request_dto.filters
            )

        total_count = await self.tenant_entity_branch_repo.find_total_count_by_query(query=query)

        query = self.tenant_entity_branch_repo.apply_sorting(
            query,
            self.request_dto.sort_by,
            self.request_dto.sort_order
        )

        query = self.tenant_entity_branch_repo.apply_pagination(
            query,
            self.request_dto.page,
            self.request_dto.page_size
        )

        tenant_entity_branches = await self.tenant_entity_branch_repo.execute_query(query=query)

        branches_data = []
        for branch in tenant_entity_branches:
            branches_data.append(branch)

        return ListTenantEntityBranchesResponse(
            data=branches_data,
            total_count=total_count,
            page=self.request_dto.page,
            page_size=self.request_dto.page_size
        )
