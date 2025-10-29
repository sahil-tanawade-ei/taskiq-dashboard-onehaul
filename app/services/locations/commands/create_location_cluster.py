from sqlalchemy.ext.asyncio import AsyncSession
from app.extensions.base_command import AsyncBaseCommand
from utility_app.services.locations.commands.create_location import CreateLocation
from utility_app.services.locations.schemas.create_location import CreateLocationRequestDto
from utility_app.constants.enums.location_enums import LocationType
from utility_app.services.locations.commands.index_typesense_location import IndexTypeSenseLocation
from app.constants.enums.location_enums import CreateCluster
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.schemas.create_tenant_location import CreateLocationRequestDto
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.locations.repositories.location_cluster_mapping_repository import LocationClusterMappingRepository
from app.services.locations.schemas.create_location_clusters import CreateClusterTenantLocationRequestDto, CreateClusterTenantLocationResponseDto
from app.core.error_handler import AppValidationError


DEFAULT_LOCATION_TYPE = LocationType.CLUSTER.value

class CreateClusterTenantLocation(AsyncBaseCommand):
    def __init__(self, request_dto: CreateClusterTenantLocationRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.location_cluster_repo = LocationClusterRepository(db_session)
        self.location_repo = TenantLocationRepository(db_session)
        self.location_cluster_mapping_repo = LocationClusterMappingRepository(db_session)

    async def execute(self) -> CreateClusterTenantLocationResponseDto:
        dto = self.request_dto
        cluster_id = int(dto.cluster_id)

        cluster = await self.location_cluster_repo.find_by_id(cluster_id)

        location_cluster_request_dto = TenantLocation(
                name = cluster.name,
                display_name = cluster.name,
                type = DEFAULT_LOCATION_TYPE,
                cluster_location_types = cluster.cluster_location_types,
                cluster_type= cluster.cluster_type
        )
        
        location = await self.location_repo.add_and_flush(location_cluster_request_dto)

        cluster.tenant_location_id = location.id
        cluster.state = CreateCluster.ACTIVE.value
        
        await self.location_cluster_repo.update_and_flush(cluster)

        draft_state = CreateCluster.DRAFT.value
        active_state = CreateCluster.ACTIVE.value

        await self.location_cluster_mapping_repo.mapping_status(cluster_id, location.id, draft_state, active_state)
        
        utility_location = await CreateLocation(request_dto=CreateLocationRequestDto(
            name=location.name,
            display_name=location.display_name,
            ascii_name= location.name,
            type = DEFAULT_LOCATION_TYPE,
            cluster_location_types = cluster.cluster_location_types,
            cluster_type= cluster.cluster_type
            )
        ).run()
        
        location_typesense = await IndexTypeSenseLocation(utility_location.id).run()

        return CreateClusterTenantLocationResponseDto(
            cluster_id=cluster_id,
            tenant_location_id=location.id,
            message="TenantLocation created and linked to cluster."
        )