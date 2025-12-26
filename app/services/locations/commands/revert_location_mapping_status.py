from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.repositories.location_cluster_mapping_repository import (
    LocationClusterMappingRepository,
)
from app.services.locations.schemas.revert_location_mapping_status import (
    RevertLocationMappingRequest,
    RevertLocationMappingResponse,
)


class RevertLocationMappingCommand(AsyncBaseCommand):
    def __init__(self, request_dto: RevertLocationMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = LocationClusterMappingRepository(db_session=db_session)

    async def execute(self) -> RevertLocationMappingResponse:
        
        if self.request_dto.location_mapping_id:
            base_condition = [
                TenantLocationMapping.id == self.request_dto.location_mapping_id,
                TenantLocationMapping.edit_state.isnot(None)
            ]
        else:    
            base_condition = [
                TenantLocationMapping.object_id == self.request_dto.cluster_id,
                TenantLocationMapping.edit_state.isnot(None)
            ]
            
        query = select(TenantLocationMapping).where(*base_condition)
        
        result = await self.repo.execute_query(query)

        for res in result:
            await self.repo.revert_action(res)
        return RevertLocationMappingResponse.model_validate(self.request_dto)
