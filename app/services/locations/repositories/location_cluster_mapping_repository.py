from sqlalchemy.future import select
from sqlalchemy.sql import Select, or_, and_
from app.core.error_handler import AppValidationError
from app.constants.enums.location_enums import CreateCluster
from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.models.tenant_location import TenantLocation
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

    async def mark_as_inactive(self, cluster_location: TenantLocationMapping) -> CreateLocationClusterMappingRequestDto:
        
        cluster_location.state = CreateCluster.INACTIVE.value
        updated_cluster_location = await self.update_columns(cluster_location)
        
        return CreateLocationClusterMappingRequestDto.model_validate(updated_cluster_location)
        
    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            or_(
                TenantLocation.name.ilike(f"%{search_query}%"),
                TenantLocation.display_name.ilike(f"%{search_query}%"),
                TenantLocation.unlo_code.ilike(f"%{search_query}%"),
            )
        )
        
    @staticmethod
    def apply_country_id_filter(query: Select, country_id: str) -> Select:
        return query.where(
            or_(
                TenantLocation.country_id == country_id
            )
        )
        
    @staticmethod
    def apply_region_id_filter(query: Select, region_id: str) -> Select:
        return query.where(
            or_(
                TenantLocation.region_id == region_id
            )
        )
    @staticmethod
    def apply_cluster_id_filter(query: Select, cluster_id: int) -> Select:
        if cluster_id is None:
            return query

        subq = (
            select(TenantLocationMapping.child_location_id)
            .where(
                and_(
                    TenantLocationMapping.object_id == cluster_id,
                    TenantLocationMapping.state == CreateCluster.ACTIVE.value,
                )
            )
        )
        return query.where(TenantLocationMapping.child_location_id.in_(subq))