from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.containers.repositories.tenant_container_repository import (
    TenantContainerRepository,
)
from app.services.containers.schemas.create_tenant_container import (
    CreateTenantContainerRequest,
    CreateTenantContainerResponse,
)
from app.services.containers.schemas.tenant_container import TenantContainerCreate


class CreateTenantContainer(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantContainerRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_container_repo = TenantContainerRepository(db_session=db_session)

    async def execute(self) -> CreateTenantContainerResponse:
        tenant_container_create_dto = TenantContainerCreate.model_validate(
            self.request_dto.to_dict()
        )

        tenant_container = await self.tenant_container_repo.create_tenant_container(
            dto=tenant_container_create_dto
        )

        return CreateTenantContainerResponse.model_validate(tenant_container)
