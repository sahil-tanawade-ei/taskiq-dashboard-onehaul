from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, distinct, desc, asc, and_
from sqlalchemy.orm import selectinload
from starlette.requests import Request
from app.extensions.base_command import AsyncBaseCommand
from utility_app.services.locations.repositories.location_repository import LocationRepository
from utility_app.services.locations.schemas.list_locations import ListLocationRead, ListLocationsResponseDto
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.schemas.list_available_locations_for_clusters import ListAvailableClusterLocationRequestDto, ListAvailableClusterLocationResponseDto, DirectFilterFields, IndirectFilterFields, AllowedFilterFields
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.models.tenant_location import TenantLocation
from app.constants.enums.location_enums import CreateCluster

class ListAvailableLocationsForClusters(AsyncBaseCommand):
    def __init__(self, request_dto: ListAvailableClusterLocationRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.repo = LocationClusterRepository(db_session)
        
    async def execute(self):

        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order
        cluster_id = filters.id

        mapping_q = (
        select(TenantLocationMapping.child_location_id)
        .where(
                and_(
                    TenantLocationMapping.state == CreateCluster.ACTIVE.value,
                )
            )
        )
        query = (
            select(TenantLocation)
            .where(TenantLocation.id.in_(mapping_q))
            .options(
                selectinload(TenantLocation.region),
                selectinload(TenantLocation.sub_region),
                selectinload(TenantLocation.country),
            )
        )
        count_q = select(func.count()).select_from(
            select(distinct(TenantLocationMapping.child_location_id).label("child_id"))
            .where(
                and_(
                    TenantLocationMapping.object_id == cluster_id,
                    TenantLocationMapping.state == CreateCluster.ACTIVE.value,
                )
            )
            .subquery()
        )
        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())
        
        count_res = await self.db_session.execute(count_q)
        total_count = int(count_res.scalar() or 0)

        offset = (page - 1) * page_limit
        paged_q = query.offset(offset).limit(page_limit)

        result = await self.db_session.execute(paged_q)
        locations: list[TenantLocation] = result.scalars().all()

        data = [ListLocationRead.model_validate(loc) for loc in locations]

        total_pages = (total_count + page_limit - 1) // page_limit if page_limit > 0 else 1

        resp = ListAvailableClusterLocationResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=total_pages,
        )
        
        return resp
        
