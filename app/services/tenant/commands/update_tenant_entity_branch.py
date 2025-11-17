from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import (
    TenantProductSeatHierarchyType,
    TenantProductSeatMappingState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.services.tenant.repositories.tenant_product_seat_mapping_repository import (
    TenantProductSeatMappingRepository,
)
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchUpdate
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingCreate,
    TenantProductSeatMappingUpdate,
)
from app.services.tenant.schemas.update_tenant_entity_branch_schema import (
    UpdateTenantEntityBranchRequest,
    UpdateTenantEntityBranchResponse,
)


class UpdateTenantEntityBranch(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantEntityBranchRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantEntityBranchResponse:
        update_dto = TenantEntityBranchUpdate.model_validate(self.request_dto)

        tenant_entity_branch = await self.tenant_entity_branch_repo.update_branch(update_dto=update_dto)

        if hasattr(self.request_dto, 'product_seats') and self.request_dto.product_seats:
            await self._create_product_seat_mappings_for_branch(tenant_entity_branch)

        await self.db_session.commit()

        return UpdateTenantEntityBranchResponse.model_validate(tenant_entity_branch)

    async def _create_product_seat_mappings_for_branch(self, updated_branch):

        existing_product_seats = await self.tenant_product_seat_mapping_repo.find_multiples({
            "tenant_id": updated_branch.tenant_id,
            "tenant_entity_id": updated_branch.tenant_entity_id,
            "tenant_entity_branch_id": updated_branch.id,
            "state": TenantProductSeatMappingState.ACTIVE.value,
            "hierarchy_type": TenantProductSeatHierarchyType.TENANT_ENTITY_BRANCH.value
        })

        existing_ids = set(ps.tenant_product_seat_id for ps in existing_product_seats)
        incoming_ids = set(ps.tenant_product_seat_id for ps in self.request_dto.product_seats)

        for product_seat_data in self.request_dto.product_seats:
            if product_seat_data.tenant_product_seat_id not in existing_ids:
                mapping_create_dto = TenantProductSeatMappingCreate(
                    tenant_id=updated_branch.tenant_id,
                    tenant_entity_id=updated_branch.tenant_entity_id,
                    tenant_entity_branch_id=updated_branch.id,
                    tenant_product_seat_id=product_seat_data.tenant_product_seat_id,
                    hierarchy_type=TenantProductSeatHierarchyType.TENANT_ENTITY_BRANCH.value
                )
                await self.tenant_product_seat_mapping_repo.create_mapping(create_dto=mapping_create_dto)

        removed_ids = existing_ids - incoming_ids
        for ps in existing_product_seats:
            if ps.tenant_product_seat_id in removed_ids:
                dto = TenantProductSeatMappingUpdate(state=TenantProductSeatMappingState.INACTIVE, id=ps.id)
                await self.tenant_product_seat_mapping_repo.update_mapping(
                    dto
                )
