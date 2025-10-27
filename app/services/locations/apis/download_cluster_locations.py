from typing import AsyncGenerator
from io import StringIO
import csv

from fastapi.responses import StreamingResponse
from starlette.requests import Request

from app.services.locations.commands.list_cluster_locations import ListClusterLocations
from app.services.locations.schemas.list_cluster_locations import (
    ListClusterLocationsRequestDto,
    ListClusterLocationsResponseDto,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
router = LocationAPIRouter()


async def _rows_to_csv_bytes(rows: list[dict]) -> AsyncGenerator[bytes, None]:
    if not rows:
        yield b""
        return

    header = list(rows[0].keys())

    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=header, extrasaction="ignore")
    writer.writeheader()
    yield buf.getvalue().encode("utf-8")
    buf.seek(0)
    buf.truncate(0)

    for r in rows:
        safe_row = {k: ("" if v is None else v) for k, v in r.items()}
        writer.writerow(safe_row)
        yield buf.getvalue().encode("utf-8")
        buf.seek(0)
        buf.truncate(0)


@router.post("/download_cluster_locations")
async def download_cluster_locations(request: Request, request_dto: ListClusterLocationsRequestDto):
    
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
    
    selected_fields = ["type", "name", "country_code", "postal_code", "location_code", "unlo_code"]

    rows = []
    for item in result_dto.data or []:
        row = item.model_dump()
            
        projected = {k: row.get(k, "") if k != "type" else cluster.cluster_location_types[0] for k in selected_fields}
        rows.append(projected)

    filename = f"{cluster.name}.csv"

    generator = _rows_to_csv_bytes(rows)

    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
    }

    return StreamingResponse(generator, media_type="text/csv", headers=headers)