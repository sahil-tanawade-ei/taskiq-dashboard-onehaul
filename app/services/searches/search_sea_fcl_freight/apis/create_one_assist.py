from starlette.requests import Request

from app.services.searches.search_sea_fcl_freight.commands.create_one_assist import (
    CreateSearchSeaFclFreightOneAssist,
)
from app.services.searches.search_sea_fcl_freight.schemas.create_search_sea_fcl_freight_one_assist_schema import (
    CreateSearchSeaFclFreightOneAssistRequest,
    CreateSearchSeaFclFreightOneAssistResponse,
)
from app.services.searches.search_sea_fcl_freight.search_sea_fcl_freight_api_router import (
    SearchSeaFclFreightApiRouter,
)

router = SearchSeaFclFreightApiRouter()


@router.post("/create_one_assist", response_model=CreateSearchSeaFclFreightOneAssistResponse)
async def create_one_assist(
        request: Request,
        request_dto: CreateSearchSeaFclFreightOneAssistRequest,

):
    db_session = request.state.db_session

    command = CreateSearchSeaFclFreightOneAssist(
        request_dto=request_dto,
        db_session=db_session,
    )

    result = await command.run()

    return CreateSearchSeaFclFreightOneAssistResponse.model_validate(
        result
    )
