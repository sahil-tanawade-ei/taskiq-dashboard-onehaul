from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.tenant_user_role import TenantUserRoleCreate, TenantUserRoleRead


class TenantUserRoleRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantUserRole)

    async def create(self, create_dto: TenantUserRoleCreate) -> TenantUserRoleRead:
        tenant_user_role = TenantUserRole(**create_dto.to_dict())
        await self.add_and_flush(tenant_user_role)
        return TenantUserRoleRead.model_validate(tenant_user_role)
