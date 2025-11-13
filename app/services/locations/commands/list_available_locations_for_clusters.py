from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, distinct, desc, asc, and_
from sqlalchemy.orm import selectinload
from starlette.requests import Request
from app.extensions.base_command import AsyncBaseCommand
from utility_app.services.locations.repositories.location_repository import LocationRepository
from utility_app.services.locations.schemas.list_locations import ListLocationRead, ListLocationsResponseDto
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.repositories.location_cluster_mapping_repository import LocationClusterMappingRepository
from app.services.locations.schemas.list_available_locations_for_clusters import ListAvailableClusterLocationRequestDto, ListAvailableClusterLocationResponseDto, DirectFilterFields, IndirectFilterFields, ListLocationWithMappingRead
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.models.tenant_location import TenantLocation
from app.constants.enums.location_enums import CreateCluster

class ListAvailableLocationsForClusters(AsyncBaseCommand):
    def __init__(self, request_dto: ListAvailableClusterLocationRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.repo = LocationClusterMappingRepository(db_session)
        
    async def execute(self):
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by or "desc"
        sort_order = self.request_dto.sort_order or "created_at"
        valid_states = [CreateCluster.ACTIVE.value]
        base_join_condition = TenantLocationMapping.child_location_id == TenantLocation.id
        query = (
            select(TenantLocation)
            .join(TenantLocationMapping, base_join_condition)
            .where(
                and_(
                    TenantLocationMapping.object_id == self.request_dto.filters.id,
                    TenantLocationMapping.state.in_(valid_states)
                )
            )
            .options(
                selectinload(TenantLocation.locality),
                selectinload(TenantLocation.region),
                selectinload(TenantLocation.sub_region),
                selectinload(TenantLocation.country),
            )
        )
        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())
        query = self.repo.apply_sorting(query, sort_by, sort_order)
        total_count = await self.repo.find_total_count_by_query(query)
        query = query.offset((page - 1) * page_limit).limit(page_limit)
        location = await self.repo.execute_query(query)
        
        data = [ListLocationWithMappingRead.model_validate(l) for l in location]
        resp = ListAvailableClusterLocationResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
        return resp
        
