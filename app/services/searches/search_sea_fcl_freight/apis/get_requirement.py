from fastapi import Query
from starlette.requests import Request

from app.services.searches.search_sea_fcl_freight.commands.get_requirement import GetRequirement
from app.services.searches.search_sea_fcl_freight.schemas.get_requirement import (
    GetRequirementRequest,
    GetRequirementResponse,
)
from app.services.searches.search_sea_fcl_freight.search_sea_fcl_freight_api_router import (
    SearchSeaFclFreightApiRouter,
)

router = SearchSeaFclFreightApiRouter()


@router.get("/get_requirement", response_model=GetRequirementResponse)
async def get_requirement(request: Request, requirement_id: int = Query(...)):
    db_session = request.state.db_session

    dto = GetRequirementRequest(requirement_id=requirement_id)
    response = await GetRequirement(request_dto=dto, db_session=db_session).run()
    return response
