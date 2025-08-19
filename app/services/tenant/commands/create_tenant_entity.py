from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.schemas.create_tenant_entity import (
    CreateTenantEntityRequest,
    CreateTenantEntityResponse,
)
from app.services.tenant.schemas.tenant_entity import TenantEntityCreate


class CreateTenantEntity(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantEntityRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)

    async def execute(self) -> CreateTenantEntityResponse:
        create_dto = TenantEntityCreate.model_validate(self.request_dto)
        tenant_entity = await self.tenant_entity_repo.create(create_dto=create_dto)
        return CreateTenantEntityResponse.model_validate(tenant_entity)


