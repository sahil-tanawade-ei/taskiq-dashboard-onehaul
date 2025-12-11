from sqlalchemy.future import select
from sqlalchemy import exists, update, case
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.sql import Select, or_, and_, cast
from app.core.error_handler import AppValidationError
from app.constants.enums.location_enums import CreateCluster, ClusterMapping
from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.schemas.create_location_clusters_mappings import (
    CreateLocationClusterMappingRequestDto
)
from app.services.locations.schemas.update_location_cluster import (
    UpdateLocationClusterDetailRequestDto,
)

class LocationClusterMappingRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantLocationMapping)

    async def bulk_create_mappings(
        self, mappings: list[TenantLocationMapping]
    ) -> list[TenantLocationMapping]:
        mappings = list(mappings)
        if not mappings:
            return []
        self.db_session.add_all(mappings)
        await self.db_session.flush()
        return mappings

    async def bulk_update_edit_state(self, object_id: int, child_ids: list[int], edit_state: str):
        if not child_ids:
            return 0
        await self.db_session.execute(
            update(TenantLocationMapping)
            .where(
                TenantLocationMapping.object_id == object_id,
                TenantLocationMapping.child_location_id.in_(child_ids)
            )
            .values(edit_state=edit_state)
        )
        await self.db_session.flush()
        return len(child_ids)

    async def get_existing_child_ids(self, object_id: int, child_ids: list[int]) -> set[int]:
        if not child_ids:
            return set()

        q = select(TenantLocationMapping.child_location_id).where(
            TenantLocationMapping.object_id == object_id,
            TenantLocationMapping.child_location_id.in_(child_ids),
        )

        res = await self.execute_query(q)
        return {int(r) for r in res if r is not None}

    async def update_mapping_status(self, cluster_id, location_id):
        await self.db_session.execute(
            update(TenantLocationMapping)
            .where(
                TenantLocationMapping.object_id == cluster_id,
                TenantLocationMapping.edit_state.isnot(None),
            )
            .values(
                state=case(
                    (
                        TenantLocationMapping.edit_state == CreateCluster.DRAFT.value,
                        CreateCluster.ACTIVE.value,
                    ),
                    (
                        TenantLocationMapping.edit_state == CreateCluster.DRAFT_DELETE.value,
                        CreateCluster.INACTIVE.value,
                    ),
                    else_=CreateCluster.INACTIVE.value,
                ),
                parent_location_id=location_id,
                edit_state=None,
            )
        )
        await self.db_session.flush()

    async def update_location_mapping_cluster(
        self, location_cluster_id: int, dto: UpdateLocationClusterDetailRequestDto
    ) -> TenantLocationMapping:
        try:
            location_cluster = await self.find_by("id", location_cluster_id)
            if not location_cluster:
                raise AppValidationError(
                    details={
                        "location_cluster_id": f"Location Cluster with id {location_cluster_id} does not exist."
                    }
                )
            for key, value in dto.to_dict(exclude_unset=True).items():
                setattr(location_cluster, key, value)

            location = await self.update_and_flush(location_cluster)

            return location
        except Exception as e:
            raise e

    async def mark_as_inactive(
        self, cluster_location: TenantLocationMapping, state: ClusterMapping
    ) -> CreateLocationClusterMappingRequestDto:
        cluster_location.edit_state = state
        updated_cluster_location = await self.update_columns(cluster_location)

        return CreateLocationClusterMappingRequestDto.model_validate(updated_cluster_location)

    async def revert_action(
        self, cluster_location: TenantLocationMapping
    ) -> CreateLocationClusterMappingRequestDto:
        cluster_location.edit_state = None
        cluster_location.state = None if cluster_location.state is None else cluster_location.state
        updated_cluster_location = await self.update_columns(cluster_location)

        return CreateLocationClusterMappingRequestDto.model_validate(updated_cluster_location)

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            or_(
                TenantLocation.name.ilike(f"%{search_query}%"),
                TenantLocation.display_name.ilike(f"%{search_query}%"),
                TenantLocation.unlo_code.ilike(f"%{search_query}%"),
            )
        )

    @staticmethod
    def apply_country_id_filter(query: Select, country_id: str) -> Select:
        return query.where(or_(TenantLocation.country_id == country_id))

    @staticmethod
    def apply_region_id_filter(query: Select, region_id: str) -> Select:
        return query.where(or_(TenantLocation.region_id == region_id))

    @staticmethod
    def apply_sub_region_id_filter(query: Select, sub_region_id: str) -> Select:
        return query.where(or_(TenantLocation.sub_region_id == sub_region_id))

    @staticmethod
    def apply_locality_id_filter(query: Select, locality_id: str) -> Select:
        return query.where(or_(TenantLocation.locality_id == locality_id))

    @staticmethod
    def apply_cluster_id_filter(query: Select, cluster_id: int) -> Select:
        if cluster_id is None:
            return query

        subq = select(1).where(
            and_(
                TenantLocationMapping.child_location_id == TenantLocation.id,
                TenantLocationMapping.object_id == cluster_id,
                TenantLocationMapping.state == CreateCluster.ACTIVE.value,
            )
        )

        return query.where(exists(subq))

    @staticmethod
    def apply_facility_type_filter(query: Select, facility_type: str) -> Select:
        return query.where(or_(TenantLocation.facility_type == facility_type))

    @staticmethod
    def apply_type_filter(query: Select, type: str) -> Select:
        return query.where(or_(TenantLocation.type == type))

    @staticmethod
    def apply_except_ids_filter(query: Select, except_ids: list[int]) -> Select:
        if except_ids:
            return query.where(~TenantLocation.id.in_(except_ids))
        return query
