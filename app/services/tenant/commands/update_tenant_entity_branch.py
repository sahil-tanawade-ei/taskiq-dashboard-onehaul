from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_branch_repository import TenantEntityBranchRepository
from app.services.tenant.schemas.update_tenant_entity_branch_schema import (
    UpdateTenantEntityBranchRequest,
    UpdateTenantEntityBranchResponse,
)
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchUpdate


class UpdateTenantEntityBranch(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantEntityBranchRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantEntityBranchResponse:
        update_dto = TenantEntityBranchUpdate.model_validate(self.request_dto)

        tenant_entity_branch = await self.tenant_entity_branch_repo.update_branch(update_dto=update_dto)
        await self.db_session.commit()
        return UpdateTenantEntityBranchResponse.model_validate(tenant_entity_branch)
