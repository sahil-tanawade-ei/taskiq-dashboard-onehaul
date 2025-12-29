from fastapi import Query
from starlette.requests import Request

from app.services.searches.search_sea_fcl_freight.commands.filters_config import FiltersConfig
from app.services.searches.search_sea_fcl_freight.schemas.filters_config import FiltersConfigRequest
from app.services.searches.search_sea_fcl_freight.search_sea_fcl_freight_api_router import (
    SearchSeaFclFreightApiRouter,
)

router = SearchSeaFclFreightApiRouter()


@router.get("/get_filters_config")
async def get_filters_config(request: Request, requirement_id: int | None = Query(default=None)):
    db_session = request.state.db_session
    dto = FiltersConfigRequest(requirement_id=requirement_id)
    response = await FiltersConfig(request_dto=dto, db_session=db_session).run()
    return response
