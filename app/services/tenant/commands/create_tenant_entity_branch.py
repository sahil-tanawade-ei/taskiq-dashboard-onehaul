from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_branch_repository import TenantEntityBranchRepository
from app.services.tenant.schemas.create_tenant_entity_branch_schema import (
    CreateTenantEntityBranchRequest,
    CreateTenantEntityBranchResponse,
)
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchCreate


class CreateTenantEntityBranch(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantEntityBranchRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)

    async def execute(self) -> CreateTenantEntityBranchResponse:
        create_dto = TenantEntityBranchCreate.model_validate(self.request_dto)
        breakpoint()
        tenant_entity_branch = await self.tenant_entity_branch_repo.create_branch(create_dto=create_dto)
        return CreateTenantEntityBranchResponse.model_validate(tenant_entity_branch)
