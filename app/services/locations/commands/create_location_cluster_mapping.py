from sqlalchemy import select, and_, or_, Select
from sqlalchemy.orm import aliased
from sqlalchemy.ext.asyncio import AsyncSession
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_mapping_repository import LocationClusterMappingRepository
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.schemas.create_location_clusters_mappings import (
    CreateLocationClusterMappingRequestDto,
    CreateLocationClusterDetailResponseDto,
    DirectFilterFields,
    IndirectFilterFields
)
from app.constants.enums.location_enums import CreateCluster
from utility_app.constants.enums.location_enums import LocationType


class CreateLocationClusterMappings(AsyncBaseCommand):
    def __init__(self, request_dto: CreateLocationClusterMappingRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = LocationClusterMappingRepository(db_session)

    async def execute(self) -> CreateLocationClusterDetailResponseDto:
        dto = self.request_dto
        filters = self.request_dto.filters
        object_id = int(dto.id)
        location_ids: set[int] = set()

        if dto.location_ids:
            for loc_id in dto.location_ids:
                if loc_id is not None:
                    location_ids.add(int(loc_id))
                    
        mapping_alias = aliased(TenantLocationMapping)    
            
        query = select(TenantLocation.id).select_from(TenantLocation)
        
        valid_states = [CreateCluster.ACTIVE.value, CreateCluster.DRAFT.value]

        join_cond = and_(
            mapping_alias.child_location_id == TenantLocation.id,
            mapping_alias.object_id == object_id,
            mapping_alias.state.in_(valid_states),
        )
        query = query.outerjoin(mapping_alias, join_cond).where(mapping_alias.id.is_(None))
        
        
        if location_ids:
            query = self.apply_location_ids_filter(query,location_ids)
            
        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

        res = await self.db_session.execute(query)
        for row in res.scalars().all():
            location_ids.add(row)

        if not location_ids:
            return CreateLocationClusterDetailResponseDto(
                id=object_id,
                name="",
                message="0 mappings created"
            )

        to_create: list[TenantLocationMapping] = []
        object_type = LocationType.CLUSTER.value
        state_value = dto.state.value if hasattr(dto.state, "value") else dto.state

        for child_id in location_ids:
            mapping = TenantLocationMapping(
                object_id=object_id,
                object_type=object_type,
                parent_location_id=None,
                child_location_id= child_id,
                state=state_value,
            )
            to_create.append(mapping)

        created = await self.repo.bulk_create_mappings(to_create)

        return CreateLocationClusterDetailResponseDto(
            id=object_id,
            name="",
            message=f"{len(created)} mappings created"
        )
    
    @staticmethod
    def apply_location_ids_filter(query: Select, location_ids: list[int]) -> Select:
        if location_ids is None:
            return query
        return query.where(TenantLocation.id.in_(location_ids))
