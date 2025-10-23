from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from app.extensions.base_command import AsyncBaseCommand
from app.constants.enums.location_enums import ClusterMapping
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.repositories.location_cluster_mapping_repository import LocationClusterMappingRepository
from app.services.locations.schemas.update_location_cluster import UpdateLocationClusterDetailRequestDto, UpdateLocationClusterDetailResponseDto


class UpdateLocationClusterDetails(AsyncBaseCommand):
    def __init__(self,request: Request, request_dto: UpdateLocationClusterDetailRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.location_cluster_repo = LocationClusterRepository(db_session)
        self.location_cluster_mapping_repo = LocationClusterMappingRepository(db_session)

    async def execute(self):
        
        request = self.normalise_to_list(self.request_dto)   
        location_cluster_id = self.request_dto.id
        
        location_cluster = await self.location_cluster_repo.update_location_cluster(
            location_cluster_id=location_cluster_id,dto=request
        )
        draft_state = ClusterMapping.DRAFT.value
        draft_delete_state = ClusterMapping.DRAFT_DELETE.value
        active_state = ClusterMapping.ACTIVE.value
        inactive_state = ClusterMapping.INACTIVE.value
        
        await self.location_cluster_mapping_repo.mapping_status(location_cluster_id, location_cluster.tenant_location_id, draft_state, active_state)
        await self.location_cluster_mapping_repo.mapping_status(location_cluster_id, location_cluster.tenant_location_id, draft_delete_state, inactive_state)
        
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
        
