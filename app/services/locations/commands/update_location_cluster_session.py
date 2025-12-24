from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_session_repository import (
    ClusterLocationSessionRepository,
)
from app.services.locations.schemas.update_location_cluster_session import (
    UpdateClusterLocationSessionRequest,
    UpdateClusterLocationSessionResponse,
)


class UpdateLocationClusterSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateClusterLocationSessionRequest):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.cluster_location_session_repo = ClusterLocationSessionRepository(db_session=db_session)

    async def execute(self) -> UpdateClusterLocationSessionResponse:
        location_cluster_session = await self.cluster_location_session_repo.find_by_id(
            self.request_dto.id
        )

        updated_data = await self.cluster_location_session_repo.update_cluster_location_session(
            cluster_location_session=location_cluster_session,
            update_dto=self.request_dto,
        )

        return UpdateClusterLocationSessionResponse.model_validate(updated_data)
