from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.schemas.tenant_location import TenantLocationCreate


class TenantLocationRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model='TenantLocation')

    async def create_tenant_location(self, dto: TenantLocationCreate) -> TenantLocation:
        try:
            location = TenantLocation(**dto.to_dict())
            await self.add_and_flush(location)

            return location
        except Exception as e:
            raise e
