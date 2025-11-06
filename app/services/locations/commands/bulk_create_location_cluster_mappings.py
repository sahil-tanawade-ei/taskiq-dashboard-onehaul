import time
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.extensions.utils.read_file import ReadFile
from app.constants.enums.location_enums import ClusterMappingSessionState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.schemas.bulk_create_location_cluster_mappings import (
    BulkCreateLocationMappingRequestDto,
    BulkCreateClusterMappingResponseDto,
)
from app.services.locations.commands.update_location_cluster_session import UpdateLocationClusterSession
from app.services.locations.schemas.update_location_cluster_session import UpdateClusterLocationSessionRequest
from app.services.locations.schemas.create_location_clusters_mappings import CreateLocationClusterMappingRequestDto
from app.services.locations.schemas.create_location_clusters import CreateClusterTenantLocationRequestDto
from app.services.locations.commands.create_location_cluster_mapping import CreateLocationClusterMappings
from app.services.locations.commands.create_location_cluster import CreateClusterTenantLocation
from app.utils.csv_manager import CSVManager
from app.utils.json_helper import deep_parse_json


class BulkCreateClusterLocationMappings(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkCreateLocationMappingRequestDto):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto
        self.location_cluster_repo = LocationClusterRepository(db_session=db_session)

    async def execute(self) -> BulkCreateClusterMappingResponseDto:
        time.sleep(15)
        location_cluster = await self._get_location_cluster()
        read_file = ReadFile(self.request_dto.csv_url)
        file_data = read_file.read_csv()
        loc_set = set(file_data.location_id)
        
        location_ids = [loc for loc in loc_set if loc is not (None or '')]
        try:
            mapping_dto = CreateLocationClusterMappingRequestDto.model_validate(
                {"id":location_cluster.id, "location_ids": location_ids}
            )
            creation_dto = CreateClusterTenantLocationRequestDto.model_validate(
                {"object_id":location_cluster.id}
            )
            await CreateLocationClusterMappings(request_dto=mapping_dto, db_session=self.db_session).run()
            await CreateClusterTenantLocation(request_dto=creation_dto, db_session=self.db_session).run()  
                 
            if self.request_dto.cluster_session_id:
                update_dto = UpdateClusterLocationSessionRequest.model_validate(
                    {"id": self.request_dto.cluster_session_id, "content": {"data":{}}, "state": ClusterMappingSessionState.ACTIVE}
                )
                await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()
            return
        except Exception as e:
            try:
                if self.request_dto.cluster_session_id:
                    update_dto = UpdateClusterLocationSessionRequest.model_validate(
                        {"id": self.request_dto.cluster_session_id, "content": {"data": {"error": str(e)}}, "state": ClusterMappingSessionState.FAILED}
                    )
                    await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()
            except Exception:
                pass
            raise

    async def _get_location_cluster(self):
        location_cluster = await self.location_cluster_repo.find_by("id", self.request_dto.cluster_id)
        if not location_cluster:
            raise AppValidationError(details={"cluster_id": "Cluster not found."})
        return location_cluster
