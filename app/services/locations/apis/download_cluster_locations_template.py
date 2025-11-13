from io import StringIO
import csv

from fastapi.responses import StreamingResponse
from starlette.requests import Request
from app.utils.csv_manager import CSVManager
from app.constants.enums.location_enums import (
    SeaportHeaders,
    PostalCodeHeaders,
    ICDHeaders,
    LocalityHeaders,
    ClusterLocationTypes,
)
from app.services.locations.commands.list_cluster_locations import ListClusterLocations
from app.services.locations.schemas.download_cluster_locations_template import (
    DownloadClusterLocationsTemplateRequestDTO,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.repositories.location_cluster_repository import (
    LocationClusterRepository,
)

router = LocationAPIRouter()


@router.post("/download_cluster_locations_template")
async def download_cluster_locations_template(
    request: Request, request_dto: DownloadClusterLocationsTemplateRequestDTO
):
    db_session = request.state.db_session
    csv_manager = CSVManager()
    cluster_repo = LocationClusterRepository(db_session=db_session)
    key_mappings = {
        ClusterLocationTypes.SEAPORT.value: [header.value for header in SeaportHeaders],
        ClusterLocationTypes.ICD.value: [header.value for header in ICDHeaders],
        ClusterLocationTypes.POSTAL_CODE.value: [header.value for header in PostalCodeHeaders],
        ClusterLocationTypes.LOCALITY.value: [header.value for header in LocalityHeaders],
    }

    try:
        cluster = await cluster_repo.find_by_id(request_dto.cluster_id)
    except Exception:
        return StreamingResponse(
            iter([b"Cluster not found"]), status_code=404, media_type="text/plain"
        )

    if not cluster:
        return StreamingResponse(
            iter([b"Cluster not found"]), status_code=404, media_type="text/plain"
        )

    location_type = (cluster.cluster_location_types[0] if cluster.cluster_location_types else ClusterLocationTypes.SEAPORT.value)
    cluster_name = cluster.name if cluster.name else ""
    headers_list = key_mappings[location_type]

    rows_count = 50
    
    rows = [{header: "" for header in headers_list} for _ in range(rows_count)]

    generator = csv_manager._rows_to_csv_bytes(rows)

    filename = f"{location_type}_{cluster_name}_template.csv"
    response_headers = {"Content-Disposition": f'attachment; filename="{filename}"'}

    return StreamingResponse(generator, media_type="text/csv", headers=response_headers)
