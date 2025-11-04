from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.repositories.location_cluster_repository import (
    LocationClusterRepository,
)
from app.services.locations.schemas.get_location_cluster_details import (
    GetLocationClusterDetailsRequest,
    GetLocationClusterDetailsResponse,
)


class GetLocationClusterDetails(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: GetLocationClusterDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.location_cluster_repo = LocationClusterRepository(db_session=db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> GetLocationClusterDetailsResponse:
        base_conditions = [
            TenantLocationClusters.tenant_entity_id == int(self.current_entity_id),
            TenantLocationClusters.id == self.request_dto.id
        ]
        query = (
            select(TenantLocationClusters)
            .where(and_(*base_conditions))
        )

        result = await self.db_session.execute(query)
        location_cluster = result.scalars().first()

        if location_cluster is None:
            raise AppValidationError(
                f"Location Cluster with id {self.request_dto.id} does not exist."
            )

        return GetLocationClusterDetailsResponse.model_validate(location_cluster).model_dump()
