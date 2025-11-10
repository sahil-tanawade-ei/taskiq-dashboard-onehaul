from sqlalchemy import select, func, distinct, literal_column, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.schemas.list_location_cluster_tags import (
    ListClusterLocationsTagsRequestDto,
    ListClusterLocationsTagsResponseDto,
    ListLocationWithMappingRead
)

class ListClusterLocationTags(AsyncBaseCommand):
    def __init__(self, request_dto: ListClusterLocationsTagsRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.repo = LocationClusterRepository(db_session=self.db_session)

    async def execute(self) -> ListClusterLocationsTagsResponseDto:
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        filters = self.request_dto.filters or {}
        search_query = filters.search_query if filters and filters.search_query else None
        term = f"%{search_query}%" if search_query else None
        
        from_clause = text("tenant_location_clusters, unnest(tenant_location_clusters.tags) AS tag")

        base = select(distinct(literal_column("tag")).label("tag")).select_from(from_clause)

        if term:
            base = base.where(literal_column("tag").ilike(term))

        query = base.order_by(literal_column("tag").asc()).offset((page - 1) * page_limit).limit(page_limit)

        count_subq = base.subquery()
        count_select = select(func.count()).select_from(count_subq)
        res_count = await self.db_session.execute(count_select)
        total_count = int(res_count.scalar() or 0)

        rows = await self.repo.execute_query(query)

        data = [ListLocationWithMappingRead.model_validate({"tag": t}) for t in rows]

        resp = ListClusterLocationsTagsResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
        return resp
