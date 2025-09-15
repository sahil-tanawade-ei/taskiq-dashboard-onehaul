from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_branch_repository import TenantEntityBranchRepository
from app.services.tenant.repositories.tenant_product_mapping_repository import TenantProductSeatMappingRepository
from app.services.tenant.schemas.create_tenant_entity_branch_schema import (
    CreateTenantEntityBranchRequest,
    CreateTenantEntityBranchResponse,
)
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchCreate
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingCreate


class CreateTenantEntityBranch(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantEntityBranchRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)

    async def execute(self) -> CreateTenantEntityBranchResponse:
        create_dto = TenantEntityBranchCreate.model_validate(self.request_dto)
        created_branch = await self.tenant_entity_branch_repo.create_branch(create_dto=create_dto)

        if self.request_dto.product_seats:
            for product_seat_data in self.request_dto.product_seats:
                mapping_create_dto = TenantProductSeatMappingCreate(
                    tenant_id=created_branch.tenant_id,
                    tenant_entity_id=created_branch.tenant_entity_id,
                    tenant_entity_branch_id=created_branch.id,
                    tenant_product_seat_id=product_seat_data.tenant_product_seat_id
                )

                await self.tenant_product_seat_mapping_repo.create_mapping(create_dto=mapping_create_dto)

        return CreateTenantEntityBranchResponse.model_validate(created_branch)
