from starlette.requests import Request
from utility_app.services.locations.commands.list_locations import ListLocations
from utility_app.services.locations.schemas.list_locations import (
    ListLocationsRequestDto,
)
from sqlalchemy.future import select
from sqlalchemy import func, or_, and_
from app.constants.enums.location_enums import CreateCluster, ClusterViewMode
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.commands.list_available_locations_for_clusters import ListAvailableLocationsForClusters
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.list_available_locations_for_clusters import ListAvailableClusterLocationRequestDto, ListAvailableClusterLocationResponseDto
from app.services.locations.helper.list_location_helper import list_location_helper
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
router = LocationAPIRouter()


@router.post("/list_available_locations_clusters", response_model=ListAvailableClusterLocationResponseDto)
async def list_available_locations_for_clusters(request: Request, request_dto: ListAvailableClusterLocationRequestDto):
    db_session = request.state.db_session
    cluster_id = request_dto.id
    mode = request_dto.mode
    if request_dto.filters and request_dto.filters.id:
        locations = await ListAvailableLocationsForClusters(request_dto, db_session).run()
    else:
        request_dto = ListLocationsRequestDto.model_validate(request_dto.model_dump())
        request_dto = list_location_helper(request_dto)
        locations = await ListLocations(request_dto).run()

    locations = await location_mapping_helper(cluster_id, locations, mode, db_session, request_dto.filters)
    return ListAvailableClusterLocationResponseDto.model_validate(locations)

async def location_mapping_helper(cluster_id, locations, mode,db_session ,filters=None) -> ListAvailableClusterLocationResponseDto:
    valid_states = [CreateCluster.ACTIVE.value, CreateCluster.DRAFT.value, CreateCluster.DRAFT_DELETE.value]  
    
    locations_data = locations.data
    cluster_id = cluster_id
    location_ids = []
        
    location_ids: list[int] = [int(loc.id) for loc in locations_data if loc.id]
    country_id = filters.country_id if filters and filters.country_id else None
    region_id = filters.region_id if filters and filters.region_id else None
    filter_cluster_id = filters.id if filters and filters.id else None

    if mode == ClusterViewMode.EDIT.value:
        base_condition = [
            and_(
                TenantLocationMapping.object_id == cluster_id,
                or_(
                    TenantLocationMapping.edit_state.in_(valid_states),
                    TenantLocationMapping.state.in_(valid_states),
                ),
            )
        ]
    elif mode == ClusterViewMode.VIEW.value:
        base_condition = [
            and_(
                TenantLocationMapping.object_id == cluster_id,
                TenantLocationMapping.state.in_(valid_states),
            )
        ]
    else:
        base_condition = []
        
    country_filter_cond = []
    region_filter_cond = []
    cluster_cond = []
    
    if country_id or region_id:
        if country_id:
            country_filter_cond = [TenantLocation.country_id == country_id]
        if region_id:
            region_filter_cond = [TenantLocation.region_id == region_id]
  
    if filter_cluster_id:
        subq = (
            select(TenantLocationMapping.child_location_id)
            .where(
                TenantLocationMapping.object_id == filter_cluster_id,
                TenantLocationMapping.state.in_(valid_states)
            )
        ).subquery()
        cluster_cond = [TenantLocationMapping.child_location_id.in_(select(subq))]
        
    count_q = (
        select(func.count())
        .select_from(TenantLocationMapping)
        .join(TenantLocation, TenantLocation.id == TenantLocationMapping.child_location_id)
        .where(
            *base_condition,
            *country_filter_cond,
            *region_filter_cond,
            *cluster_cond
        )
    )
    count_res = await db_session.execute(count_q)
    total_selected_count = int(count_res.scalar() or 0)
    q = (
        select(TenantLocationMapping.child_location_id, TenantLocationMapping.id)
        .where(
            TenantLocationMapping.child_location_id.in_(location_ids),
            *base_condition
        )
    )

    res = await db_session.execute(q)
    rows = res.all()
    mapping_map = {r[0]: r[1] for r in rows}
    out_data = []
    
    for loc in locations_data:
        item = loc.model_dump()
        child_id = int(item.get("id"))
        item["location_mapping_id"] = mapping_map.get(child_id)
        out_data.append(item)
        
    resp_dict = locations.model_dump()
    resp_dict["data"] = out_data
    resp_dict["total_selected_count"] = total_selected_count

    return ListAvailableClusterLocationResponseDto.model_validate(resp_dict)
