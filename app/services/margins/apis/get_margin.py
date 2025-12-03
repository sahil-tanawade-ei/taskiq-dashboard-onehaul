from fastapi import Query
from starlette.requests import Request

from app.services.margins.commands.get_margin import GetMargin
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.get_margin import GetMarginRequest, GetMarginResponse

router = MarginAPIRouter()

@router.get("/get_margin", response_model=GetMarginResponse)
async def get_margin(request: Request, margin_id: int = Query(..., alias="id")):
    db_session = request.state.db_session
    request_dto = GetMarginRequest(id=margin_id)
    response = await GetMargin(request_dto=request_dto, db_session=db_session).run()
    return GetMarginResponse(margin=response.margin, margin_attributes=response.margin_attributes)