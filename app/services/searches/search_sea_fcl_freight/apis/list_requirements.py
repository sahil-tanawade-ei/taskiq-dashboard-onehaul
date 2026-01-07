from starlette.requests import Request

from app.services.searches.search_sea_fcl_freight.commands.list_search_sea_fcl_freight_requirements import \
    ListSearchSeaFclFreightRequirements
from app.services.searches.search_sea_fcl_freight.schemas.list_search_sea_fcl_freight_requirements import \
    ListSearchSeaFclFreightRequirementsRequest, ListSearchSeaFclFreightRequirementsResponse
from app.services.searches.search_sea_fcl_freight.search_sea_fcl_freight_api_router import (
    SearchSeaFclFreightApiRouter,
)

router = SearchSeaFclFreightApiRouter()


@router.post("/list_requirements", response_model=ListSearchSeaFclFreightRequirementsResponse)
async def list_requirements(request: Request, request_dto: ListSearchSeaFclFreightRequirementsRequest):
    db_session = request.state.db_session
    result = await ListSearchSeaFclFreightRequirements(request_dto=request_dto, db_session=db_session).run()
    return result
