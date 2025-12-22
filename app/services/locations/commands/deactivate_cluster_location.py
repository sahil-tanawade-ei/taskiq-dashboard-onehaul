from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.location_enums import ClusterMapping
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.repositories.location_cluster_mapping_repository import (
    LocationClusterMappingRepository,
)
from app.services.locations.schemas.deactivate_cluster_location import (
    DeactivateClusterLocationRequest,
    DeactivateClusterLocationResponse,
)


class DeactivateClusterLocation(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateClusterLocationRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = LocationClusterMappingRepository(db_session=db_session)

    async def execute(self) -> DeactivateClusterLocationResponse:
        
        if isinstance(self.request_dto.location_mapping_id, list):
            mapping_id = self.request_dto.location_mapping_id
        else:
            mapping_id = [self.request_dto.location_mapping_id]
            
        state = self.request_dto.state
        
        query = select(TenantLocationMapping).where(
            TenantLocationMapping.id.in_(mapping_id)
        )

        result = await self.db_session.execute(query)
        location_mappings = result.scalars().all()

        for mappings in location_mappings:
            if mappings and mappings.state == ClusterMapping.ACTIVE.value:
                state = ClusterMapping.DRAFT_DELETE.value
            else:
                state = ClusterMapping.INACTIVE.value
            await self.repo.mark_as_inactive(mappings ,state)
            
        return DeactivateClusterLocationResponse.model_validate(self.request_dto)
