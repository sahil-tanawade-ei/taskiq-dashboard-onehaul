from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantProductSeatHierarchyType, TenantProductUnitState
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.services.tenant.repositories.tenant_product_seat_mapping_repository import (
    TenantProductSeatMappingRepository,
)
from app.services.tenant.repositories.tenant_product_unit_repository import (
    TenantProductUnitsRepository,
)
from app.services.tenant.schemas.create_tenant_entity_branch_schema import (
    CreateTenantEntityBranchRequest,
    CreateTenantEntityBranchResponse,
)
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchCreate
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingCreate,
)
from app.services.tenant.schemas.tenant_product_units_schema import (
    TenantProductUnitsCreate,
    TenantProductUnitsUpdate,
)


class CreateTenantEntityBranch(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantEntityBranchRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)
        self.tenant_product_units_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> CreateTenantEntityBranchResponse:
        create_dto = TenantEntityBranchCreate(**self.request_dto.to_dict())

        created_branch = await self.tenant_entity_branch_repo.create_branch(create_dto=create_dto)

        await self.create_product_seats(created_branch=created_branch)

        await self.create_product_units(created_branch=created_branch)

        return CreateTenantEntityBranchResponse.model_validate(created_branch)

    async def create_product_seats(self, created_branch):
        for product_seat_data in self.request_dto.product_seats:
            mapping_create_dto = TenantProductSeatMappingCreate(
                tenant_id=created_branch.tenant_id,
                tenant_entity_id=created_branch.tenant_entity_id,
                tenant_product_seat_id=product_seat_data.tenant_product_seat_id,
                hierarchy_type=TenantProductSeatHierarchyType.TENANT_ENTITY_BRANCH.value,
                tenant_entity_branch_id=created_branch.id
            )

            await self.tenant_product_seat_mapping_repo.create_mapping(create_dto=mapping_create_dto)

    async def create_product_units(self, created_branch):
        existing_units = await self.tenant_product_units_repo.get_by_branch_id(
            branch_id=created_branch.id
        )

        existing_seat_ids = {unit.tenant_product_seat_id for unit in existing_units}

        current_seat_ids = {
            product_seat_data.tenant_product_seat_id for product_seat_data in
            self.request_dto.product_seats}

        for product_seat_data in self.request_dto.product_seats:
            seat_id = product_seat_data.tenant_product_seat_id

            if seat_id not in existing_seat_ids:
                mapping_create_dto = {
                    "tenant_id": created_branch.tenant_id,
                    "tenant_entity_id": created_branch.tenant_entity_id,
                    "tenant_product_seat_id": seat_id,
                    "tenant_entity_branch_id": created_branch.id
                }

                product_unit_dto = TenantProductUnitsCreate(**mapping_create_dto)

                name = product_seat_data.product_unit_name

                formatted_name = ' '.join(word.capitalize() for word in name.split('_')) + ' Product Unit'

                product_unit_dto.name = formatted_name

                await self.tenant_product_units_repo.create_units(create_dto=product_unit_dto)

        for unit in existing_units:
            if unit.tenant_product_seat_id not in current_seat_ids:
                update_dto = TenantProductUnitsUpdate(
                    id=unit.id,
                    state=TenantProductUnitState.INACTIVE,
                )
                await self.tenant_product_units_repo.update_units(update_dto=update_dto)
