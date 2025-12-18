from typing import Any

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.tenant_enums import TenantUserRoleState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.tenant_user_role import TenantUserRoleCreate, TenantUserRoleRead


class TenantUserRoleRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantUserRole)

    async def create(self, create_dto: TenantUserRoleCreate) -> TenantUserRoleRead:
        tenant_user_role = await self.find_or_initialized_by(
            {
                "tenant_user_id": create_dto.tenant_user_id,
                "tenant_entity_id": create_dto.tenant_entity_id,
                "platform_mode": create_dto.platform_mode,
                "tenant_entity_branch_id": create_dto.tenant_entity_branch_id,
                "tenant_product_seat_id": create_dto.tenant_product_seat_id,
                "tenant_product_unit_id": create_dto.tenant_product_unit_id,
                "oh_role_id": create_dto.oh_role_id,
            }
        )

        for key, value in create_dto.to_dict().items():
            setattr(tenant_user_role, key, value)

        await self.add_and_flush(tenant_user_role)

        return TenantUserRoleRead.model_validate(tenant_user_role)

    async def deactivate_tenant_user_role(self, tenant_user_role: TenantUserRole) -> TenantUserRoleRead:
        try:
            tenant_user_role.state = TenantUserRoleState.INACTIVE.value
            await self.update_and_flush(tenant_user_role)
            return TenantUserRoleRead.model_validate(tenant_user_role)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"tenant_user_role": "Failed to deactivate tenant user role."}) from e

    async def fetch_active_roles(self, filters: dict[str, Any]) -> list[TenantUserRoleRead]:
        query = select(TenantUserRole).where(TenantUserRole.state == TenantUserRoleState.ACTIVE.value)

        for field, value in filters.items():
            query = query.where(getattr(TenantUserRole, field) == value)

        tenant_user_roles = await self.execute_query(query=query)

        return [TenantUserRoleRead.model_validate(role) for role in tenant_user_roles]
