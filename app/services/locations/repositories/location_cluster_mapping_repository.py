from sqlalchemy.future import select
from sqlalchemy.sql import Select, or_
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.models.tenant_location import TenantLocation
from utility_app.services.locations.models.location import Location
from app.services.locations.schemas.create_location_clusters_mappings import CreateLocationClusterMappingRequestDto
from app.services.locations.schemas.update_location_cluster import UpdateLocationClusterDetailRequestDto
from app.services.locations.schemas.list_available_locations_for_clusters import ListAvailableClusterLocationRequestDto, ListAvailableClusterLocationResponseDto


class LocationClusterMappingRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantLocationMapping)

    async def create_location_mapping_cluster(self, dto: CreateLocationClusterMappingRequestDto) -> TenantLocationMapping:
        try:
            for mapping in dto:
                mappings = TenantLocationMapping(**mapping.to_dict())
            await self.add_and_flush(mappings)

            return mappings
        except Exception as e:
            raise e
    
    async def update_location_mapping_cluster(self, location_cluster_id: int, dto: UpdateLocationClusterDetailRequestDto) -> TenantLocationMapping:
        try:
            location_cluster = await self.find_by('id', location_cluster_id)
            if not location_cluster:
                raise AppValidationError(
                    details={"location_cluster_id": f"Location Cluster with id {location_cluster_id} does not exist."}
                )
            for key, value in dto.to_dict(exclude_unset=True).items():
                setattr(location_cluster, key, value)
                
            location = await self.update_and_flush(location_cluster)
            
            return location
        except Exception as e:
            raise e

    async def get_all_locations_for_cluster_query(self, request_dto: ListAvailableClusterLocationRequestDto) -> ListAvailableClusterLocationResponseDto:
        query = []
        return query
    
    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            or_(
                Location.name.ilike(f"%{search_query}%"),
                Location.display_name.ilike(f"%{search_query}%"),
                Location.unlo_code.ilike(f"%{search_query}%"),
            )
        )

    @staticmethod
    def apply_cluster_id_filter(query: Select, search_query: str) -> Select:
        return  query.where(~Location.country_id.in_(search_query))