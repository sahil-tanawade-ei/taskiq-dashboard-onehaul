from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_, func
from starlette.requests import Request
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.constants.enums.location_enums import ClusterViewMode
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.repositories.location_cluster_repository import (
    LocationClusterRepository,
)
from app.services.locations.repositories.location_cluster_mapping_repository import LocationClusterMappingRepository
from app.services.locations.schemas.get_location_cluster_details import (
    GetLocationClusterDetailsRequest,
    GetLocationClusterDetailsResponse,
)


class GetLocationClusterDetails(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: GetLocationClusterDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.location_cluster_repo = LocationClusterRepository(db_session=db_session)
        self.location_cluster_mapping_repo = LocationClusterMappingRepository(db_session=db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> GetLocationClusterDetailsResponse:
        base_conditions = [
            TenantLocationClusters.tenant_entity_id == int(self.current_entity_id),
            TenantLocationClusters.id == self.request_dto.id
        ]
        query = select(TenantLocationClusters).where(and_(*base_conditions))

        result = await self.db_session.execute(query)
        location_cluster = result.scalars().first()

        if location_cluster is None:
            raise AppValidationError(
                f"Location Cluster with id {self.request_dto.id} does not exist."
            )
        resp_dict = GetLocationClusterDetailsResponse.model_validate(location_cluster).model_dump()

        if self.request_dto.mode == ClusterViewMode.EDIT.value:
            cluster_id = int(self.request_dto.id)
            draft_state = "draft"
            draft_delete_state = "draft_delete"

            draft_count_q = (
                select(func.count())
                .select_from(TenantLocationMapping)
                .where(
                    TenantLocationMapping.object_id == cluster_id,
                    or_(
                        TenantLocationMapping.state == draft_state,
                        TenantLocationMapping.edit_state == draft_state,
                    ),
                )
            )
            draft_count_res = await self.location_cluster_mapping_repo.execute_query(draft_count_q)

            draft_delete_count_q = (
                select(func.count())
                .select_from(TenantLocationMapping)
                .where(
                    TenantLocationMapping.object_id == cluster_id,
                    or_(
                        TenantLocationMapping.state == draft_delete_state,
                        TenantLocationMapping.edit_state == draft_delete_state,
                    ),
                )
            )
            draft_delete_count_res = await self.location_cluster_mapping_repo.execute_query(draft_delete_count_q)
            breakpoint()

            resp_dict["added_draft"] = draft_count_res[0]
            resp_dict["deleted_draft"] = draft_delete_count_res[0]
            resp_dict["total_draft"] = draft_count_res[0] + draft_delete_count_res[0]

        return GetLocationClusterDetailsResponse.model_validate(resp_dict)
