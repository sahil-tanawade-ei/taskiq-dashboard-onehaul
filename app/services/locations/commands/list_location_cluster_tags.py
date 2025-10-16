from typing import List
from sqlalchemy import select, func, String, distinct, literal_column
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select
from sqlalchemy.orm import aliased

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

        unnest_expr = func.unnest(TenantLocationClusters.tags)

        query = select(distinct(unnest_expr).label("tag")).select_from(TenantLocationClusters)

        if search_query:
            query = query.where(
                func.array_to_string(TenantLocationClusters.tags, " ").ilike(search_query)
            )
        
        query = query.order_by(literal_column("tag").asc()).offset((page - 1) * page_limit).limit(page_limit)
        
        count_select = select(func.count(distinct(TenantLocationClusters.tags))).select_from(TenantLocationClusters)
        if search_query:
            count_select = count_select.where(
                func.array_to_string(TenantLocationClusters.tags, " ").ilike(search_query)
            )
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