from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from watchfiles import awatch

from app.constants.enums.tenant_enums import TenantEntityUserState
from app.services.tenant.schemas.deactivate_tenant_entity_user import RequestDeactivateTenantEntityUserDto, \
    ResponseDeactivateTenantEntityUserDto
from app.extensions.base_command import BaseCommand
from app.services.tenant.repositories.tenant_entity_user_repository import TenantEntityUserRepository
from app.services.tenant.models.tenant_entity_user import TenantEntityUser
from app.services.tenant.schemas.tenant_entity_user import TenantEntityUserUpdate


class DeactivateTenantEntityUser(BaseCommand):
    def __init__(self, request_dto: RequestDeactivateTenantEntityUserDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_user_repo = TenantEntityUserRepository(self.db_session)

    async def execute(self) -> ResponseDeactivateTenantEntityUserDto:
        query = select(TenantEntityUser).where(
            or_(
                TenantEntityUser.tenant_entity_id == self.request_dto.tenant_entity_id,
                TenantEntityUser.user_id == self.request_dto.user_id
            )
        )
        breakpoint()
        result = await self.db_session.execute(query)

        tenant_entity_user = result.scalar_one_or_none()
        tenant_entity_user = TenantEntityUserUpdate(id= tenant_entity_user.id,state=TenantEntityUserState.INACTIVE)

        response  = await self.tenant_entity_user_repo.update_tenant_entity_user(data=tenant_entity_user)
        return ResponseDeactivateTenantEntityUserDto(**response.to_dict())