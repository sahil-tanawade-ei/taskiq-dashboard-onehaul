from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.location_enums import ClusterMappingSessionState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location_cluster_mapping_sessions import (
    ClusterMappingSessions,
)
from app.services.locations.schemas.location_cluster_session import (
    ClusterLocationSessionCreate,
    ClusterLocationSessionRead,
    ClusterLocationSessionUpdate,
)


class ClusterLocationSessionRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=ClusterMappingSessions)

    async def create(self, cluster_location_session: ClusterLocationSessionCreate) -> ClusterLocationSessionRead:
        try:
            cluster_location_session = ClusterMappingSessions(**cluster_location_session.to_dict())
            await self.add_and_flush(cluster_location_session)
            return ClusterLocationSessionRead.model_validate(cluster_location_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def get_current_by_cluster_id(self, cluster_id: int) -> ClusterLocationSessionRead | None:
        try:
            query = (
                select(ClusterMappingSessions).where(ClusterMappingSessions.cluster_id == cluster_id).
                order_by(ClusterMappingSessions.created_at.desc()).limit(1)
            )

            cluster_location_sessions = await self.execute_query(query)
            cluster_location_session = cluster_location_sessions[0] if cluster_location_sessions else None

            return ClusterLocationSessionRead.model_validate(cluster_location_session) if cluster_location_session else None
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
        

    async def update_cluster_location_session(
            self, cluster_location_session: ClusterMappingSessions, update_dto: ClusterLocationSessionUpdate
    ) -> ClusterLocationSessionRead:
        try:

            for key, value in update_dto.to_dict(mode='python', exclude_unset=True).items():
                setattr(cluster_location_session, key, value)

            await self.update_and_flush(cluster_location_session)

            return ClusterLocationSessionRead.model_validate(cluster_location_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def update_location_cluster_session_state(
            self, location_cluster_session_id: int, new_state: ClusterMappingSessionState
    ) -> ClusterLocationSessionRead | None:
        try:
            location_cluster_session = await self.find_by_id(location_cluster_session_id)

            if not location_cluster_session:
                return None

            location_cluster_session.state = new_state.value
            await self.update_and_flush(location_cluster_session)

            return ClusterLocationSessionRead.model_validate(location_cluster_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

