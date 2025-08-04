from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from watchfiles import awatch

from app.services.tenant.schemas.create_tenant_entity_user import ResponseTenantEntityUserDto, \
    RequestTenantEntityUserDto
from app.extensions.base_command import BaseCommand
from app.services.tenant.repositories.tenant_entity_user_repository import TenantEntityUserRepository
from app.services.tenant.schemas.tenant_entity_user import TenantEntityUserRead, TenantEntityUserCreate, \
    TenantEntityUserUpdate
from app.services.tenant.models.tenant_entity_user import TenantEntityUser
from app.constants.enums.tenant_enums import TenantEntityUserState

class CreateTenantEntityUser(BaseCommand):
    def __init__(self, request_dto: RequestTenantEntityUserDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_user_repo = TenantEntityUserRepository(self.db_session)

    async def execute(self) -> TenantEntityUserRead:
        query = select(TenantEntityUser).where(
            or_(
                TenantEntityUser.tenant_entity_id == self.request_dto.tenant_entity_id,
                TenantEntityUser.user_id == self.request_dto.user_id
            )
        )
        result = await self.db_session.execute(query)

        tenant_entity_user = result.scalar_one_or_none()

        if tenant_entity_user:
            response = await self._update_tenant_entity_user(tenant_entity_user)
        else:
            response = await self._create_tenant_entity_user()

        return TenantEntityUserRead(**response.to_dict())

    async def _create_tenant_entity_user(self):
        tenant_entity_user = TenantEntityUserCreate.model_validate(self.request_dto.to_dict())

        return await self.tenant_entity_user_repo.create_tenant_entity_user(data=tenant_entity_user)

    async def _update_tenant_entity_user(self, tenant_entity_user_record):
        tenant_entity_user = TenantEntityUserUpdate(id= tenant_entity_user_record.id,state=TenantEntityUserState.ACTIVE)

        return await self.tenant_entity_user_repo.update_tenant_entity_user( data=tenant_entity_user)
