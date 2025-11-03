from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, and_, or_
from starlette.requests import Request
from sqlalchemy.orm import selectinload
from app.constants.enums.location_enums import CreateCluster
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.schemas.list_location_clusters import (
    ListLocationClustersRequestDto,
    ListLocationClustersResponseDto,
    ListLocationWithMappingRead,
    DirectFilterFields,
    IndirectFilterFields,
)
from app.services.locations.repositories.location_cluster_repository import (
    LocationClusterRepository,
)


class ListLocationClusters(AsyncBaseCommand):
    def __init__(
        self,
        request: Request,
        request_dto: ListLocationClustersRequestDto,
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = LocationClusterRepository(db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> ListLocationClustersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        valid_states = [CreateCluster.ACTIVE.value, CreateCluster.DRAFT.value]

        base_conditions = [
            TenantLocationClusters.tenant_entity_id == int(self.current_entity_id),
            TenantLocationClusters.is_deleted == False,
        ]

        query = (
            select(TenantLocationClusters)
            .where(and_(*base_conditions))
            .options(
                selectinload(TenantLocationClusters.added_by_user),
                selectinload(TenantLocationClusters.tenant_location),
            )
        )
        query = self.repo.apply_direct_filter(
            query, filters, DirectFilterFields.model_fields.keys()
        )
        query = self.repo.apply_indirect_filter(
            query, filters, IndirectFilterFields.model_fields.keys()
        )
        total_count = await self.repo.find_total_count_by_query(query)
        query = query.offset((page - 1) * page_limit).limit(page_limit)
        query = self.repo.apply_sorting(query, sort_by, sort_order)
        locations = await self.repo.execute_query(query)

        cluster_ids = [loc.id for loc in locations]

        mapping_counts = {}

        if cluster_ids:
            count_q = (
                select(TenantLocationMapping.object_id, func.count().label("mapping_count"))
                .where(
                    TenantLocationMapping.object_id.in_(cluster_ids),
                    or_(
                        TenantLocationMapping.state.in_(valid_states),
                        and_(
                            TenantLocationMapping.parent_location_id.isnot(None),
                            TenantLocationMapping.edit_state.in_(valid_states),
                        ),
                    ),
                )
                .group_by(TenantLocationMapping.object_id)
            )
            res = await self.db_session.execute(count_q)
            for object_id, count in res.all():
                mapping_counts[int(object_id)] = int(count)

        data = []
        for loc in locations:
            temp = ListLocationWithMappingRead.model_validate(loc)
            loc_dict = temp.model_dump()
            loc_dict["total_location_count"] = mapping_counts.get(loc.id, 0)
            data.append(ListLocationWithMappingRead.model_validate(loc_dict))

        return ListLocationClustersResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )