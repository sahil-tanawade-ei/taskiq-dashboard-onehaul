from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.location_enums import CreateClusterMethod, ClusterMappingSessionType, ClusterMappingSessionState
from app.services.locations.helper.create_location_cluster_session_helper import _create_location_cluster_session
from app.services.locations.schemas.create_location_cluster_details import CreateLocationClusterDetailRequestDto, CreateLocationClusterDetailResponseDto, CreateLocationClusterDetailRead
from app.core.error_handler import (
    AppValidationError,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_repository import (
    LocationClusterRepository,
)
from app.services.locations.schemas.create_location_cluster_details import (
    CreateLocationClusterDetailRequestDto,
    CreateLocationClusterDetailResponseDto,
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
            
        payload = {
            **request.to_dict(),
            "added_by_user_id": self.current_user['id'],
            "tenant_id": self.current_tenant,
            "tenant_entity_id": self.current_tenant_entity_id,
            "addition_mode": CreateClusterMethod.BULK.value if self.request_dto.addition_mode == CreateClusterMethod.BULK.value else CreateClusterMethod.MANUAL.value
        }

        location_cluster_request_dto = CreateLocationClusterDetailRead.model_validate(payload)

        result = await self.location_cluster_repo.duplicate_name_check(location_cluster_request_dto=location_cluster_request_dto)
        if result:
            raise AppValidationError("Cluster name already exists")

        location_cluster = await self.location_cluster_repo.create_location_cluster(location_cluster_request_dto)

        if self.request_dto.addition_mode == CreateClusterMethod.BULK.value:
            await _create_location_cluster_session(
                db_session=self.db_session,
                cluster_id=location_cluster.id,
                session_type=ClusterMappingSessionType.INITIAL,
                session_state=ClusterMappingSessionState.IN_PROGRESS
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
        
