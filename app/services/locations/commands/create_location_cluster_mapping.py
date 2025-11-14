from sqlalchemy import select, and_, or_, Select, update
from sqlalchemy.orm import aliased
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_mapping_repository import LocationClusterMappingRepository
from app.services.locations.commands.get_current_cluster_mapping_session import GetCurrentClusterLocationSession
from app.services.locations.schemas.get_current_location_cluster_mapping_session import (
    GetCurrentClusterLocationSessionRequest,
)
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.schemas.create_location_clusters_mappings import (
    CreateLocationClusterMappingRequestDto,
    CreateLocationClusterMappingResponseDto,
    DirectFilterFields,
    IndirectFilterFields,
    AllowedFilterFields,
)
from app.constants.enums.location_enums import CreateCluster, CreateClusterMethod, ClusterMappingSessionState, ClusterMappingSessionType
from utility_app.constants.enums.location_enums import LocationType
from app.core.error_handler import AppValidationError
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.schemas.update_location_cluster_session import UpdateClusterLocationSessionRequest
from app.services.locations.commands.update_location_cluster_session import UpdateLocationClusterSession
from app.services.locations.commands.find_or_create_tenant_location import FindOrCreateTenantLocation
from app.services.locations.schemas.find_or_create_location import FindOrCreateLocationRequestDto


class CreateLocationClusterMappings(AsyncBaseCommand):
    def __init__(self, request_dto: CreateLocationClusterMappingRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = LocationClusterMappingRepository(db_session)
        self.repo_location_cluster = LocationClusterRepository(db_session)

    async def execute(self) -> CreateLocationClusterMappingResponseDto:
        dto = self.request_dto
        filters = self.request_dto.filters
        object_id = int(dto.id)
        location_ids: set[int] = set()
        session_id = self.request_dto.session_id.id if self.request_dto.session_id else None
        try:
            if dto.location_ids:
                for loc_id in dto.location_ids:
                    if loc_id is not None:
                        location_ids.add(int(loc_id))

            mapping_alias = aliased(TenantLocationMapping)

            cluster = await self.repo_location_cluster.find_by_id(object_id)
            if not cluster:
                raise AppValidationError(details={"cluster_id": "Cluster not found."})

            cluster_types = cluster.cluster_location_types or []
            cluster_addition_mode = cluster.addition_mode or "manual"

            location_type = None
            location_facility_type = None

            for loc_type in cluster_types:
                location_type = loc_type if loc_type in ["postal_code"] else location_type
                location_facility_type = loc_type if loc_type in ["seaport", "icd"] else location_facility_type

            if filters is None:
                filters = AllowedFilterFields()
            else:

                try:
                    existing = filters.model_dump() if hasattr(filters, "model_dump") else filters.to_dict()
                    filters = AllowedFilterFields.model_validate(existing)
                except Exception:
                    filters = AllowedFilterFields() if filters is None else AllowedFilterFields.model_validate(filters.model_dump() if hasattr(filters, "model_dump") else filters)

            if getattr(filters, "type", None) in (None, ""):
                filters.type = location_type
            if getattr(filters, "facility_type", None) in (None, ""):
                filters.facility_type = location_facility_type

            query = select(TenantLocation.id).select_from(TenantLocation).where(
                TenantLocation.type != LocationType.CLUSTER.value)

            valid_states = [CreateCluster.ACTIVE.value, CreateCluster.DRAFT.value]

            join_cond = and_(
                mapping_alias.child_location_id == TenantLocation.id,
                mapping_alias.object_id == object_id,
                mapping_alias.state.in_(valid_states),
            )
            query = query.outerjoin(mapping_alias, join_cond).where(mapping_alias.id.is_(None))

            if location_ids:
                query = self.apply_location_ids_filter(query, location_ids)

            query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
            query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

            res = await self.db_session.execute(query)
            for row in res.scalars().all():
                location_ids.add(row)

            if not location_ids:
                return CreateLocationClusterMappingResponseDto(
                    id=object_id,
                    name="",
                    message="0 mappings created"
                )

            existing_q = (
                select(TenantLocationMapping)
                .where(
                    and_(
                    TenantLocationMapping.object_id == object_id,
                    TenantLocationMapping.child_location_id.in_(list(location_ids))
                    )
                )
            )
            existing_mappings = await self.repo.execute_query(existing_q)
            existing_child_ids = {m.child_location_id for m in existing_mappings}

            draft_state = CreateCluster.DRAFT.value
            to_update_child_ids = list(existing_child_ids)
            updated_count = 0

            if to_update_child_ids:
                await self.db_session.execute(
                    update(TenantLocationMapping)
                    .where(
                        TenantLocationMapping.object_id == object_id,
                        TenantLocationMapping.child_location_id.in_(to_update_child_ids)
                    )
                    .values(edit_state=draft_state)
                )
                await self.db_session.flush()
                updated_count = len(to_update_child_ids)

            missing_child_ids = set(location_ids) - existing_child_ids

            if missing_child_ids:
                exist_in_tenant_q = select(TenantLocation.id).where(TenantLocation.id.in_(list(missing_child_ids)))
                exist_in_tenant_res = await self.db_session.execute(exist_in_tenant_q)
                exist_in_tenant_ids = {r for r, in exist_in_tenant_res.all()}

                utility_ids_to_create = list(missing_child_ids - exist_in_tenant_ids)

                if utility_ids_to_create:
                    find_or_create_dto = FindOrCreateLocationRequestDto(
                        utility_location_ids=utility_ids_to_create,
                        tenant_id=cluster.tenant_id
                    )
                    created_map = await FindOrCreateTenantLocation(request_dto=find_or_create_dto, db_session=self.db_session).run()
                    mapping_util_to_tenant = {m.utility_location_id: m.tenant_location_id for m in created_map.locations}
                    replaced_tenant_ids = {mapping_util_to_tenant[u] for u in mapping_util_to_tenant if mapping_util_to_tenant[u]}
                    missing_child_ids = (missing_child_ids - set(mapping_util_to_tenant.keys())) | replaced_tenant_ids

            to_create: list[TenantLocationMapping] = []
            object_type = LocationType.CLUSTER.value

            for child_id in missing_child_ids:
                mapping = TenantLocationMapping(
                    object_id=object_id,
                    object_type=object_type,
                    parent_location_id=None,
                    child_location_id=child_id,
                    edit_state=draft_state,
                )
                to_create.append(mapping)

            created = []
            if to_create:
                self.db_session.add_all(to_create)
                await self.db_session.flush()
                created = to_create

            total_created = len(created)
            total_updated = updated_count

            if cluster_addition_mode == CreateClusterMethod.MANUAL.value:
                update_dto = UpdateClusterLocationSessionRequest.model_validate(
                    {
                        "id": session_id,
                        "state": ClusterMappingSessionState.ACTIVE,
                    }
                )
                await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()
                await self.db_session.commit()

            return CreateLocationClusterMappingResponseDto(
                id=object_id,
                name="",
                message=f"{total_created} mappings created, {total_updated} mappings reactivated"
            )
        except Exception as e:
            try:
                if session_id:
                    update_dto = UpdateClusterLocationSessionRequest.model_validate(
                        {"id": session_id, "state": ClusterMappingSessionState.FAILED}
                    )
                    await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()
                    await self.db_session.commit()
            except Exception:
                await self.db_session.rollback()
                pass
            raise
    @staticmethod
    def apply_location_ids_filter(query: Select, location_ids: list[int]) -> Select:
        if location_ids is None:
            return query
        return query.where(TenantLocation.id.in_(location_ids))
