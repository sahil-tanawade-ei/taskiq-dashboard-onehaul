from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from utility_app.services.locations.commands.delete_typesense_location import DeleteTypesenseLocationCommand
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.schemas.deactivate_cluster import (
    DeactivateClusterRequest,
    DeactivateClusterResponse,
)


class DeactivateCluster(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateClusterRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = LocationClusterRepository(db_session=db_session)
        self.location_repo = TenantLocationRepository(db_session=db_session)

    async def execute(self) -> DeactivateClusterResponse:
        
        id = self.request_dto.cluster_id    
        query = await self.repo.find_by_id(id)
        result = await self.repo.mark_as_inactive(query)
        location = await self.location_repo.find_by_id(query.tenant_location_id)
        location_typesense = await DeleteTypesenseLocationCommand(location.utility_location_id).run()
            
        return DeactivateClusterResponse.model_validate({"cluster_id": result.id}) 