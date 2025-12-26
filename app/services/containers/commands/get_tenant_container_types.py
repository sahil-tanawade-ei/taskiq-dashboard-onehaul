from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.containers.repositories.tenant_container_repository import (
    TenantContainerRepository,
)


class GetTenantContainerTypes(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: None = None):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.tenant_container_repo = TenantContainerRepository(db_session=db_session)

    async def execute(self) -> list[str]:
        container_types = await self.tenant_container_repo.get_distinct_container_types()
        return container_types
