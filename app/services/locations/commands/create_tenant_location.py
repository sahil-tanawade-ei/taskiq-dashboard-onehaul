from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.locations.schemas.create_tenant_location import CreateLocationRequestDto


class CreateTenantLocation(BaseCommand):
    def __init__(self, request_dto: CreateLocationRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_location_repo = TenantLocationRepository(db_session)

    async def execute(self):
        tenant_location_create_dto = self.request_dto.model_dump(exclude_none=True)

        tenant_location = await self.tenant_location_repo.create_tenant_location(
            tenant_location_create_dto
        )

        return {"id": tenant_location.id, "name": tenant_location.name}
