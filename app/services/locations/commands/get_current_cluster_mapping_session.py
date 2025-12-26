from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_session_repository import (
    ClusterLocationSessionRepository,
)
from app.services.locations.schemas.get_current_location_cluster_mapping_session import (
    GetCurrentClusterLocationSessionRequest,
    GetCurrentClusterLocationSessionResponse,
)


class GetCurrentClusterLocationSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetCurrentClusterLocationSessionRequest):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.location_cluster_session_repo = ClusterLocationSessionRepository(db_session=db_session)

    async def execute(self) -> GetCurrentClusterLocationSessionResponse:
        cluster_location_session = await self.location_cluster_session_repo.get_current_by_cluster_id(
            cluster_id=self.request_dto.cluster_id
        )
        response = GetCurrentClusterLocationSessionResponse.model_validate(cluster_location_session)
        return response
