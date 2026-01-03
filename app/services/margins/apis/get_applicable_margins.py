from starlette.requests import Request

from app.services.margins.commands.get_applicable_margins import GetApplicableMargins
from app.services.margins.schemas.get_applicable_margins import (
    GetApplicableMarginsRequest,
    GetApplicableMarginsResponse,
)
from app.services.margins.margin_api_router import MarginAPIRouter

router = MarginAPIRouter()

@router.post("/get_applicable_margins", response_model=GetApplicableMarginsResponse)
async def get_applicable_margins(request: Request, request_dto: GetApplicableMarginsRequest):
    db_session = request.state.db_session
    response = await GetApplicableMargins(request_dto=request_dto, db_session=db_session).execute()
    return response

