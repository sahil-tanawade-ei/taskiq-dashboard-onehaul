from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_session_repository import (
    ClusterLocationSessionRepository,
)
from app.services.locations.schemas.create_location_cluster_session import (
    CreateClusterLocationSessionRequest,
    CreateClusterLocationSessionResponse,
)
from app.services.locations.schemas.location_cluster_session import ClusterLocationSessionCreate


class CreateClusterLocationSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateClusterLocationSessionRequest):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.location_session_repo = ClusterLocationSessionRepository(db_session)

    async def execute(self) -> CreateClusterLocationSessionResponse:
        create_dto = ClusterLocationSessionCreate.model_validate(self.request_dto)

        created_location_cluster_session = await self.location_session_repo.create(create_dto)

        return CreateClusterLocationSessionResponse.model_validate(created_location_cluster_session)
