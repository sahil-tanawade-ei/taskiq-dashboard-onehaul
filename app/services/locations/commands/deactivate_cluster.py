from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from utility_app.services.locations.commands.delete_typesense_location import DeleteTypesenseLocationCommand
from utility_app.constants.enums.location_enums import LocationState
from app.extensions.base_command import AsyncBaseCommand
from utility_app.services.locations.commands.update_location import UpdateLocation
from utility_app.services.locations.schemas.update_location import UpdateLocationRequest
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.schemas.deactivate_cluster import (
    DeactivateClusterRequest,
    DeactivateClusterResponse,
)
from app.core.error_handler import AppValidationError


class DeactivateCluster(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateClusterRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.cluster_repo = LocationClusterRepository(db_session=db_session)
        self.location_repo = TenantLocationRepository(db_session=db_session)

    async def execute(self) -> DeactivateClusterResponse:
        cluster_id = self.request_dto.cluster_id

        cluster = await self.cluster_repo.find_by_id(cluster_id)
        if not cluster:
            raise AppValidationError("Cluster not found.")

        deleted_cluster = await self.cluster_repo.mark_as_inactive(cluster)

        tenant_location_id = deleted_cluster.tenant_location_id
        
        if tenant_location_id:
            tenant_location = await self.location_repo.find_by_id(tenant_location_id)
            utility_location_id = tenant_location.utility_location_id
            utility_location = await UpdateLocation(request_dto=UpdateLocationRequest(
                id = tenant_location.utility_location_id,
                state = LocationState.INACTIVE.value
                )
            ).run()
            breakpoint()
            if utility_location:
                await DeleteTypesenseLocationCommand(utility_location_id).run()

        return DeactivateClusterResponse.model_validate({"cluster_id": deleted_cluster.id})
