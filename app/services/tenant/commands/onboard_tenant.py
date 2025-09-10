from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_entity_branch_repository import TenantEntityBranchRepository
from app.services.tenant.repositories.tenant_product_mapping_repository import TenantProductSeatMappingRepository
from app.services.product_seat.repositories.tenant_product_seat_repository import TenantProductSeatRepository
from app.services.tenant.schemas.onboard_tenant_schema import (
    OnboardTenantRequest,
    OnboardTenantResponse,
)
from app.services.tenant.schemas.tenant_entity import TenantEntityCreate
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchCreate
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingCreate
from app.services.product_seat.schema.tenant_product_seat_schema import TenantProductSeatCreate


class OnboardTenant(AsyncBaseCommand):
    def __init__(self, request_dto: OnboardTenantRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_seat_repo = TenantProductSeatRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)

    async def execute(self) -> OnboardTenantResponse:
        tenant_entity = None
        created_product_seats = []
        created_branch = None

        if self.request_dto.tenant_entity:
            tenant_entity_create_dto = TenantEntityCreate.model_validate(self.request_dto.tenant_entity)
            tenant_entity = await self.tenant_entity_repo.create(create_dto=tenant_entity_create_dto)

            if tenant_entity:
                branch_create_dto = TenantEntityBranchCreate(
                    tenant_id=tenant_entity.tenant_id,
                    tenant_entity_id=tenant_entity.id,
                    name=tenant_entity.legal_name,  # Same name as tenant entity
                    nickname=tenant_entity.short_name,
                    is_auto_created=True  # Mark as auto-created since it's part of onboarding
                )
                created_branch = await self.tenant_entity_branch_repo.create_branch(create_dto=branch_create_dto)

        if self.request_dto.product_seats and tenant_entity:
            for product_seat_data in self.request_dto.product_seats:
                product_seat_create_dto = TenantProductSeatCreate.model_validate(product_seat_data)
                created_product_seat = await self.tenant_product_seat_repo.create_tenant_product_seat(
                    payload=product_seat_create_dto
                )
                created_product_seats.append(created_product_seat)

                mapping_create_dto = TenantProductSeatMappingCreate(
                    tenant_id=tenant_entity.tenant_id,
                    tenant_entity_id=tenant_entity.id,
                    tenant_entity_branch_id=created_branch.id if created_branch else None,
                    tenant_product_seat_id=created_product_seat.id
                )
                await self.tenant_product_seat_mapping_repo.create_mapping(create_dto=mapping_create_dto)

        response_data = self.request_dto.model_dump()

        return OnboardTenantResponse.model_validate(response_data)
