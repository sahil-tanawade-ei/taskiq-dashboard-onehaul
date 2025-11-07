from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from utility_app.services.locations.commands.update_location import UpdateLocation
from utility_app.services.locations.schemas.update_location import UpdateLocationRequest
from utility_app.constants.enums.location_enums import LocationType
from utility_app.services.locations.commands.index_typesense_location import IndexTypeSenseLocation
from app.extensions.base_command import AsyncBaseCommand
from app.constants.enums.location_enums import ClusterMapping
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.repositories.location_cluster_mapping_repository import LocationClusterMappingRepository
from app.services.locations.schemas.update_location_cluster import UpdateLocationClusterDetailRequestDto, UpdateLocationClusterDetailResponseDto

DEFAULT_LOCATION_TYPE = LocationType.CLUSTER.value
class UpdateLocationClusterDetails(AsyncBaseCommand):
    def __init__(self,request: Request, request_dto: UpdateLocationClusterDetailRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.location_repo = TenantLocationRepository(db_session)
        self.location_cluster_repo = LocationClusterRepository(db_session)
        self.location_cluster_mapping_repo = LocationClusterMappingRepository(db_session)

    async def execute(self):
        
        request = self.normalise_to_list(self.request_dto)   
        location_cluster_id = self.request_dto.id
        
        location_cluster = await self.location_cluster_repo.update_location_cluster(
            location_cluster_id=location_cluster_id,dto=request
        )
        await self.location_cluster_mapping_repo.update_mapping_status(location_cluster_id, location_cluster.tenant_location_id)
        
        location_cluster_request_dto = await self.location_repo.find_by_id(location_cluster.tenant_location_id)
        
        if location_cluster_request_dto:
            location_cluster_request_dto.name = location_cluster.name if self.request_dto.name else location_cluster_request_dto.name
            location_cluster_request_dto.display_name = location_cluster.name if self.request_dto.name else location_cluster_request_dto.display_name
            location_cluster_request_dto.cluster_type = location_cluster.cluster_type if self.request_dto.cluster_type else location_cluster_request_dto.cluster_type
            location_cluster_request_dto.tags = location_cluster.tags if self.request_dto.tags else location_cluster_request_dto.tags
            location = await self.location_repo.update_and_flush(location_cluster_request_dto)
            
            utility_location = await UpdateLocation(request_dto=UpdateLocationRequest(
                id = location.utility_location_id,
                name=location_cluster.name,
                display_name=location_cluster.name,
                ascii_name= location_cluster.name,
                cluster_type= location_cluster.cluster_type,
                tags=location_cluster.tags
                )
            ).run()
            
            location_typesense = await IndexTypeSenseLocation(utility_location.id).run()
        
        return UpdateLocationClusterDetailResponseDto.model_validate(location_cluster)
    
    @staticmethod
    def normalise_to_list(request_dto):
        location_type = request_dto.cluster_location_types
        tags = request_dto.tags
        
        if isinstance(location_type,str):
            location_type = [location_type]
        
        if isinstance(tags,str):
            tags = [tags]
            
        request_dto.cluster_location_types = location_type
        request_dto.tags = tags
        
        return request_dto
        
