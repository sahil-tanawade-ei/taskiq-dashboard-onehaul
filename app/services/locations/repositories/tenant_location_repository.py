from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.schemas.tenant_location import TenantLocationCreate


class TenantLocationRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model='TenantLocation')

    async def create_tenant_location(
            self, tenant_location_create_dto: TenantLocationCreate
    ) -> TenantLocation:
        try:
            location_payload = tenant_location_create_dto.model_dump(exclude_none=True)
            location_payload["type"] = tenant_location_create_dto.type.value
            location = TenantLocation(**location_payload)

            self.db_session.add(location)
            await self.db_session.flush()
            return location
        except Exception as e:
            raise e
