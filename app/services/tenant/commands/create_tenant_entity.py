from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantProductSeatHierarchyType
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_product_seat_mapping_repository import (
    TenantProductSeatMappingRepository,
)
from app.services.tenant.repositories.tenant_product_unit_repository import (
    TenantProductUnitsRepository,
)
from app.services.tenant.schemas.create_tenant_entity import (
    CreateTenantEntityRequest,
    CreateTenantEntityResponse,
)
from app.services.tenant.schemas.tenant_entity import TenantEntityCreate
from app.services.tenant.schemas.tenant_entity_branch import (
    TenantEntityBranchCreate,
    TenantEntityBranchRead,
)
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingCreate,
)
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsCreate


class CreateTenantEntity(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantEntityRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)
        self.tenant_product_units_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> CreateTenantEntityResponse:
        create_dto = TenantEntityCreate(**self.request_dto.to_dict())

        created_entity = await self.tenant_entity_repo.create(create_dto=create_dto)

        created_branch = await self.__create_branch(created_entity)

        await self.create_default_product_seats(created_entity, created_branch)

        await self.db_session.commit()

        return CreateTenantEntityResponse.model_validate(created_entity)

    async def __create_branch(self, created_entity) -> TenantEntityBranchRead:
        branch_create_dto = TenantEntityBranchCreate(
            tenant_id=created_entity.tenant_id,
            tenant_entity_id=created_entity.id,
            name=f"{created_entity.legal_name} (Self Branch)",
            short_name=created_entity.short_name,
            is_auto_created=True
        )

        return await self.tenant_entity_branch_repo.create_branch(create_dto=branch_create_dto)

    async def create_default_product_seats(self, created_entity, created_branch):
        if self.request_dto.product_seats:
            for product_seat_data in self.request_dto.product_seats:

                mapping_create_dto = TenantProductSeatMappingCreate(
                    tenant_id=created_entity.tenant_id,
                    tenant_entity_id=created_entity.id,
                    tenant_product_seat_id=product_seat_data.tenant_product_seat_id,
                    hierarchy_type=TenantProductSeatHierarchyType.TENANT_ENTITY.value
                )

                await self.tenant_product_seat_mapping_repo.create_mapping(create_dto=mapping_create_dto)

                mapping_create_dto.tenant_entity_branch_id = created_branch.id

                mapping_create_dto.hierarchy_type = TenantProductSeatHierarchyType.TENANT_ENTITY_BRANCH.value

                await self.tenant_product_seat_mapping_repo.create_mapping(create_dto=mapping_create_dto)

                product_unit_dto = TenantProductUnitsCreate(**mapping_create_dto.to_dict())

                product_unit_dto.tenant_entity_branch_id = created_branch.id if created_branch else None

                name = product_seat_data.product_unit_name
                formatted_name = ' '.join(word.capitalize() for word in name.split('_')) + ' Product Unit'
                product_unit_dto.name = formatted_name

                await self.tenant_product_units_repo.create_units(create_dto=product_unit_dto)
