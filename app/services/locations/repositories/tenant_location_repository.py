from sqlalchemy.future import select

from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.schemas.tenant_location import (
    TenantLocationCreate,
    TenantLocationCreateFromUtility,
    TenantLocationRead,
)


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

    async def get_tenant_locations_by_utility_ids(self, utility_location_ids: list[int]) -> list[TenantLocationRead]:
        try:
            stmt = select(TenantLocation).where(TenantLocation.utility_location_id.in_(utility_location_ids))
            result = await self.db_session.execute(stmt)
            locations = result.scalars().all()

            return [TenantLocationRead.model_validate(location) for location in locations]
        except Exception as e:
            raise e

    async def bulk_create_tenant_locations(
            self, dtos: list[TenantLocationCreateFromUtility]
    ) -> list[TenantLocationRead]:
        try:
            locations = [TenantLocation(**dto.to_dict()) for dto in dtos]
            self.db_session.add_all(locations)
            await self.db_session.flush()

            return [TenantLocationRead.model_validate(location) for location in locations]
        except Exception as e:
            raise e
