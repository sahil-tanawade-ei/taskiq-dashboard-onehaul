from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantProductSeatHierarchyType, TenantProductSeatMappingState
from app.extensions.base_command import AsyncBaseCommand
from app.core.error_handler import AppDatabaseError
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_product_seat_mapping_repository import TenantProductSeatMappingRepository
from app.services.tenant.repositories.tenant_product_unit_repository import TenantProductUnitsRepository

from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingCreate, \
    TenantProductSeatMappingUpdate
from app.services.tenant.schemas.update_tenant_entity_schema import (
    UpdateTenantEntityRequest,
    UpdateTenantEntityResponse,
)

class UpdateTenantEntity(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantEntityRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)
        self.product_unit_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantEntityResponse:
        try:
            updated_entity = await self.tenant_entity_repo.update(self.request_dto)

            if self.request_dto.product_seats:
                if await self.function_mapping_exists():
                    raise AppDatabaseError("Invalid product, Function mapping already")

            await self._create_product_seat_mappings(updated_entity)

            await self.db_session.commit()
            return UpdateTenantEntityResponse.model_validate(updated_entity)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to update tenant entity: {e}") from e

    async def _create_product_seat_mappings(self, updated_entity):
        existing_product_seats = await self.tenant_product_seat_mapping_repo.find_multiples({
            "tenant_id": updated_entity.tenant_id,
            "tenant_entity_id": updated_entity.id,
            "state": TenantProductSeatMappingState.ACTIVE.value,
            "hierarchy_type": TenantProductSeatHierarchyType.TENANT_ENTITY.value
        })

        existing_ids = set(ps.tenant_product_seat_id for ps in existing_product_seats)
        incoming_ids = set(ps.tenant_product_seat_id for ps in self.request_dto.product_seats)

        removed_ids = existing_ids - incoming_ids

        if removed_ids:
            results = await self.product_unit_repo.is_functional_mapping_exists(tenant_id=updated_entity.tenant_id,
                                                                                tenant_entity_id=updated_entity.id,
                                                                                tenant_product_seat_ids=removed_ids)

            if results:
                raise AppDatabaseError(f"Product seat cannot be removed as functional mapping exists")

        for product_seat_data in self.request_dto.product_seats:
            if product_seat_data.tenant_product_seat_id not in existing_ids:
                mapping_create_dto = TenantProductSeatMappingCreate(
                    tenant_id=updated_entity.tenant_id,
                    tenant_entity_id=updated_entity.id,
                    tenant_product_seat_id=product_seat_data.tenant_product_seat_id,
                    hierarchy_type=TenantProductSeatHierarchyType.TENANT_ENTITY.value
                )
                await self.tenant_product_seat_mapping_repo.create_mapping(create_dto=mapping_create_dto)

        for ps in existing_product_seats:
            if ps.tenant_product_seat_id in removed_ids:
                update_dto = TenantProductSeatMappingUpdate(id=ps.id, state=TenantProductSeatMappingState.INACTIVE)

                await self.tenant_product_seat_mapping_repo.update_mapping(
                    update_dto

                )

    async def function_mapping_exists(self):
        pass
