from sqlalchemy.future import select

from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.schemas.create_location_cluster import CreateLocationClusterDetailRequestDto


class LocationClusterRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session)

    async def create_location_cluster(self, dto: CreateLocationClusterDetailRequestDto) -> TenantLocationClusters:
        try:
            location = TenantLocationClusters(**dto.to_dict())
            await self.add_and_flush(location)

            return location
        except Exception as e:
            raise e
    
    # async def update_location
