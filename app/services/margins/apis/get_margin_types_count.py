from starlette.requests import Request
from fastapi import Query

from app.db.transaction import transaction
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.commands.get_margin_types_count import GetMarginTypesCount
from app.services.margins.schemas.get_margin_types_count import GetMarginTypesCountResponse

router = MarginAPIRouter()

@router.get("/get_margin_types_count", response_model=GetMarginTypesCountResponse)
async def get_margin_types_count(request: Request):
    db_session = request.state.db_session
    command = GetMarginTypesCount(db_session=db_session)
    result = await command.execute()
    return result
