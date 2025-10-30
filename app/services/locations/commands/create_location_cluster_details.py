from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from sqlalchemy import select, func
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.schemas.create_location_cluster_details import CreateLocationClusterDetailRequestDto, CreateLocationClusterDetailResponseDto
from app.core.error_handler import (
    AppValidationError,
)

class CreateLocationClusterDetails(AsyncBaseCommand):
    def __init__(self,request: Request, request_dto: CreateLocationClusterDetailRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.location_cluster_repo = LocationClusterRepository(db_session)
        self.current_user = request.state.current_user
        self.current_tenant = request.state.current_tenant.id
        self.current_tenant_entity_id = request.state.current_tenant_entity_id

    async def execute(self):
        
        request = self.normalise_to_list(self.request_dto)   
                     
        location_cluster_request_dto = CreateLocationClusterDetailRequestDto.model_validate(
            {
                **request.to_dict(),
                "added_by_user_id": self.current_user['id'],
                "tenant_id": self.current_tenant,
                "tenant_entity_id": self.current_tenant_entity_id,
            }
        )
        query = select(TenantLocationClusters).where(
            func.lower(TenantLocationClusters.name) == func.lower(location_cluster_request_dto.name),
            TenantLocationClusters.tenant_entity_id == location_cluster_request_dto.tenant_entity_id
        )
        result = await self.location_cluster_repo.execute_query(query)

        if result:
            raise AppValidationError("Cluster name already exists")
        
        location_cluster = await self.location_cluster_repo.create_location_cluster(
            location_cluster_request_dto
        )

        return CreateLocationClusterDetailResponseDto.model_validate(location_cluster)
    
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
        
