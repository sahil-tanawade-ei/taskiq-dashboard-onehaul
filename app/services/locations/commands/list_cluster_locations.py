from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.constants.enums.location_enums import CreateCluster, ClusterViewMode
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.repositories.location_cluster_mapping_repository import (
    LocationClusterMappingRepository,
)
from app.services.locations.schemas.list_cluster_locations import (
    ListClusterLocationsRequestDto,
    ListClusterLocationsResponseDto,
    DownloadListLocationRead,
    DownloadListClusterLocationsResponseDto,
    DirectFilterFields,
    IndirectFilterFields,
    ListLocationWithMappingRead,
)


class ListClusterLocations(AsyncBaseCommand):
    def __init__(self, request_dto: ListClusterLocationsRequestDto, db_session: AsyncSession, page_download = False):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.repo = LocationClusterMappingRepository(db_session)
        self.page_download = page_download

    async def execute(self) -> DownloadListClusterLocationsResponseDto:
        filters = self.request_dto.filters or {}
        mode = self.request_dto.mode 
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order
        valid_states = [CreateCluster.ACTIVE.value, CreateCluster.DRAFT.value]
        base_join_condition = TenantLocationMapping.child_location_id == TenantLocation.id

        if mode == ClusterViewMode.EDIT.value:
            base_condition = [
                and_(
                    TenantLocationMapping.object_id == self.request_dto.id,
                    or_(
                        TenantLocationMapping.edit_state.in_(valid_states),
                        TenantLocationMapping.state.in_(valid_states),
                    ),
                )
            ]
        elif mode == ClusterViewMode.VIEW.value:
            base_condition = [
                and_(
                    TenantLocationMapping.object_id == self.request_dto.id,
                    TenantLocationMapping.state.in_(valid_states),
                )
            ]
        else:
            base_condition = []
            
        query = (
            select(TenantLocation,TenantLocationMapping)
            .join(TenantLocationMapping, base_join_condition)
            .where(*base_condition)
            .options(
                selectinload(TenantLocation.region),
                selectinload(TenantLocation.sub_region),
                selectinload(TenantLocation.country),
            )
        )

        query = self.repo.apply_direct_filter(
            query, filters, DirectFilterFields.model_fields.keys()
        )
        query = self.repo.apply_indirect_filter(
            query, filters, IndirectFilterFields.model_fields.keys()
        )
        total_count = await self.repo.find_total_count_by_query(query)
        if not self.page_download:
            query = query.offset((page - 1) * page_limit).limit(page_limit)
        query = self.repo.apply_sorting(query, sort_by, sort_order)
        res = await self.db_session.execute(query)
        rows = res.all()

        data = []

        for row in rows:
            loc_obj = row[0]
            mapping_id = row[1]
            loc_dict = DownloadListLocationRead.model_validate(loc_obj).model_dump()
            loc_dict["location_mapping_id"] = mapping_id.id
            loc_dict["state"] = mapping_id.state
            loc_dict["edit_state"] = mapping_id.edit_state

            data.append(DownloadListLocationRead.model_validate(loc_dict))

        resp = DownloadListClusterLocationsResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit if page_limit else total_count,
            total_pages=(total_count + page_limit - 1) // page_limit if page_limit else 1,
        )

        return resp
