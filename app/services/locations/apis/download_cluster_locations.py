from io import StringIO
import csv

from fastapi.responses import StreamingResponse
from starlette.requests import Request
from app.utils.csv_manager import CSVManager
from app.constants.enums.location_enums import ClusterLocationTypes
from app.services.locations.commands.list_cluster_locations import ListClusterLocations
from app.services.locations.schemas.list_cluster_locations import (
    ListClusterLocationsRequestDto,
    ListClusterLocationsResponseDto,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
router = LocationAPIRouter()

@router.post("/download_cluster_locations")
async def download_cluster_locations(request: Request, request_dto: ListClusterLocationsRequestDto):
    csv_manager = CSVManager()
    db_session = request.state.db_session
    page_download = True
    
    result_dto: ListClusterLocationsResponseDto = await ListClusterLocations(
        request_dto, db_session, page_download
    ).run()
    
    cluster_location = LocationClusterRepository(db_session=db_session)
    cluster = None
    
    try:
        cluster = await cluster_location.find_by_id(request_dto.id)
    except Exception:
        return StreamingResponse(b"Cluster not found", status_code=404)
    if cluster.cluster_location_types == ClusterLocationTypes.POSTAL_CODE.value:
        selected_fields = ["type", "name", "country_code", "postal_code", "location_code"]
    if cluster.cluster_location_types == ClusterLocationTypes.LOCALITY.value:
        selected_fields = ["type", "name", "country_code", "postal_code", "location_code"]
    if cluster.cluster_location_types == ClusterLocationTypes.SEAPORT.value:
        selected_fields = ["type", "name", "country_code", "unlo_code"]
    if cluster.cluster_location_types == ClusterLocationTypes.ICD.value:
        selected_fields = ["type", "name", "country_code", "unlo_code"]

    rows = []
    for item in result_dto.data or []:
        row = item.model_dump()
            
        projected = {k: row.get(k, "") if k != "type" else cluster.cluster_location_types[0] for k in selected_fields}
        rows.append(projected)

    filename = f"{cluster.name}.csv"

    generator = csv_manager._rows_to_csv_bytes(rows)

    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
    }

    return StreamingResponse(generator, media_type="text/csv", headers=headers)