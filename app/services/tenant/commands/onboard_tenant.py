from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantPreferenceType, TenantProductSeatHierarchyType
from app.extensions.base_command import AsyncBaseCommand
from app.services.product_seat.repositories.tenant_product_seat_repository import (
    TenantProductSeatRepository,
)
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_preference_repository import TenantPreferenceRepository
from app.services.tenant.repositories.tenant_product_seat_mapping_repository import (
    TenantProductSeatMappingRepository,
)
from app.services.tenant.repositories.tenant_product_unit_repository import (
    TenantProductUnitsRepository,
)
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.schemas.onboard_tenant_schema import (
    OnboardTenantRequest,
    OnboardTenantResponse,
)
from app.services.tenant.schemas.tenant_entity import TenantEntityCreate
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchCreate
from app.services.tenant.schemas.tenant_preference_schema import TenantPreferenceUpsert
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingCreate,
)
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsCreate
from app.services.tenant.schemas.tenant_schema import TenantCreate


class OnboardTenant(AsyncBaseCommand):
    def __init__(self, request_dto: OnboardTenantRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_repo = TenantRepository(db_session=db_session)
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_seat_repo = TenantProductSeatRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)
        self.tenant_product_units_repo = TenantProductUnitsRepository(db_session=db_session)
        self.tenant_preference_repo = TenantPreferenceRepository(db_session=db_session)

    async def execute(self) -> OnboardTenantResponse:
        tenant_create_dto = TenantCreate.model_validate(self.request_dto.tenant)
        created_tenant = await self.tenant_repo.create_tenant(data=tenant_create_dto)

        await self.create_totp_tenant_preference(created_tenant)

        created_entity = None
        created_branch = None

        if self.request_dto.tenant_entity:
            entity_data = self.request_dto.tenant_entity.model_dump()
            entity_data['tenant_id'] = created_tenant.id

            entity_create_dto = TenantEntityCreate.model_validate(entity_data)
            created_entity = await self.tenant_entity_repo.create(create_dto=entity_create_dto)

            if created_entity:
                branch_create_dto = TenantEntityBranchCreate(
                    tenant_id=created_tenant.id,
                    tenant_entity_id=created_entity.id,
                    name=created_entity.legal_name,
                    short_name=created_entity.short_name,
                    is_auto_created=True
                )

                created_branch = await self.tenant_entity_branch_repo.create_branch(create_dto=branch_create_dto)

        if self.request_dto.product_seats:
            for product_seat_data in self.request_dto.product_seats:
                mapping_create_dto = TenantProductSeatMappingCreate(
                    tenant_id=created_tenant.id,
                    tenant_entity_id=created_entity.id,
                    tenant_product_seat_id=product_seat_data.tenant_product_seat_id,
                    state=product_seat_data.state,
                    hierarchy_type=TenantProductSeatHierarchyType.TENANT.value
                )
                product_seat_mapping = await self.tenant_product_seat_mapping_repo.create_mapping(
                    create_dto=mapping_create_dto)

                product_unit_dto = TenantProductUnitsCreate(**mapping_create_dto.to_dict())

                product_unit_dto.tenant_entity_branch_id = created_branch.id if created_branch else None
                product_unit_dto.tenant_product_seat_mapping_id = product_seat_mapping.id

                await self.tenant_product_units_repo.create_units(create_dto=product_unit_dto)
        return OnboardTenantResponse.model_validate(created_tenant)

    async def create_totp_tenant_preference(self, created_tenant):

        upsert_dto = TenantPreferenceUpsert(
            tenant_id=created_tenant.id,
            preference_type=TenantPreferenceType.TOTP_IMPLEMENTATION,
            data={"is_totp_implemented": False}
        )

        await self.tenant_preference_repo.upsert_tenant_preference(upsert_dto=upsert_dto)
