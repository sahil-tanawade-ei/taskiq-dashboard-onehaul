from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantEntityUserState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_entity_user import TenantEntityUser
from app.services.tenant.schemas.tenant_entity_user import (
    TenantEntityUserCreate,
    TenantEntityUserRead,
    TenantEntityUserUpdate,
)


class TenantEntityUserRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantEntityUser)

    async def create_tenant_entity_user(self, data: TenantEntityUserCreate) -> TenantEntityUserRead:
        breakpoint()
        tenant_entity_user = await self.find_or_initialized_by(
            {"user_id": data.user_id, "tenant_entity_id": data.tenant_entity_id}
        )

        tenant_entity_user.state = data.state
        try:
            await self.add_and_flush(tenant_entity_user)
            return TenantEntityUserRead.model_validate(tenant_entity_user)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating tenant: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant creation: {e!s}") from e

    async def deactivate_tenant_entity_user(self, tenant_entity_user_id: int) -> TenantEntityUserRead:
        tenant_entity_user = await self.find_by_id(tenant_entity_user_id)

        if not tenant_entity_user:
            raise AppDatabaseError(f"Tenant entity user with ID {tenant_entity_user_id} not found.")

        tenant_entity_user.state = TenantEntityUserState.INACTIVE.value

        try:
            await self.add_and_flush(tenant_entity_user)
            return TenantEntityUserRead.model_validate(tenant_entity_user)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while deactivating tenant entity user: {e!s}") from e
        except Exception as e:
            raise e

    async def update_tenant_entity_user(self, data: TenantEntityUserUpdate) -> TenantEntityUserRead:
        tenant_entity_user = await self.find_by_id(data.id)
        update_fields = data.to_dict(exclude_unset=True, exclude={"id"})

        for field, value in update_fields.items():
            setattr(tenant_entity_user, field, value)

        try:
            self.db_session.add(tenant_entity_user)
            await self.db_session.flush()
            return TenantEntityUserRead.model_validate(tenant_entity_user)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating tenant: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant update: {e!s}") from e
