from sqlalchemy.future import select
from sqlalchemy.sql import Select, or_, and_
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.constants.enums.location_enums import CreateCluster
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.schemas.create_location_cluster_details import CreateLocationClusterDetailRequestDto
from app.services.locations.schemas.update_location_cluster import UpdateLocationClusterDetailRequestDto
class LocationClusterRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantLocationClusters)

    async def create_location_cluster(self, dto: CreateLocationClusterDetailRequestDto) -> TenantLocationClusters:
        try:
            location = TenantLocationClusters(**dto.to_dict())
            await self.add_and_flush(location)

            return location
        except Exception as e:
            raise e
    
    async def update_location_cluster(self, location_cluster_id: int, dto: UpdateLocationClusterDetailRequestDto) -> TenantLocationClusters:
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
    