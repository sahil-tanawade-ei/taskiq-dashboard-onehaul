from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantProductUnitState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_product_unit import TenantProductUnit
from app.services.tenant.schemas.tenant_product_units_schema import (
    TenantProductUnitsCreate,
    TenantProductUnitsRead,
    TenantProductUnitsUpdate,
)


class TenantProductUnitsRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantProductUnit)

    async def create_units(self, create_dto: TenantProductUnitsCreate) -> TenantProductUnitsRead:
        try:
            units_data = create_dto.to_dict()
            tenant_product_units = TenantProductUnit(**units_data)
            self.db_session.add(tenant_product_units)
            await self.db_session.flush()

            return TenantProductUnitsRead.model_validate(tenant_product_units)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to create tenant product  units: {e!s}") from e

    async def update_units(self, update_dto: TenantProductUnitsUpdate) -> TenantProductUnitsRead:
        try:
            units = await self.find_by_id(update_dto.id)
            if not units:
                raise AppDatabaseError(f"Tenant product units with id {update_dto.id} not found")

            update_data = update_dto.to_dict(exclude_unset=True, exclude={'id'})
            for field, value in update_data.items():
                if hasattr(units, field):
                    setattr(units, field, value)

            await self.db_session.flush()
            return TenantProductUnitsRead.model_validate(units)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to update tenant product  units: {e!s}") from e

    async def get_by_branch_id(self, branch_id: int) -> list[TenantProductUnit]:
        try:
            filters = {"tenant_entity_branch_id": branch_id, "state": TenantProductUnitState.ACTIVE.value}
            return await self.find_multiples(filters)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to get product units by branch id: {e!s}") from e

    async def is_functional_mapping_exists(self, tenant_id, tenant_entity_id, tenant_product_seat_ids: list[int]) -> bool:
        try:
            from sqlalchemy import select

            from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
            from app.services.tenant.models.tenant_user_functional_mapping import (
                TenantUserFunctionalMapping,
            )
            stmt = (
                select(TenantUserFunctionalMapping.id)
                .join(
                    TenantProductUnit,
                    TenantProductUnit.id == TenantUserFunctionalMapping.tenant_product_unit_id
                )
                .where(
                    TenantProductUnit.tenant_id == tenant_id,
                    TenantProductUnit.tenant_entity_id == tenant_entity_id,
                    TenantProductUnit.tenant_product_seat_id.in_(tenant_product_seat_ids),
                    TenantProductUnit.state == TenantProductUnitState.ACTIVE.value,
                    TenantUserFunctionalMapping.tenant_id == tenant_id,
                    TenantUserFunctionalMapping.tenant_entity_id == tenant_entity_id,
                    TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value,
                )
                .limit(1)
            )
            result = await self.db_session.execute(stmt)
            return bool(result.scalar())
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to check functional mapping existence: {e!s}") from e