from starlette.requests import Request
from fastapi import Query

from app.db.transaction import transaction
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.commands.get_margin_types_count import GetMarginTypesCount
from app.services.margins.schemas.get_margin_types_count import GetMarginTypesCountRequest, GetMarginTypesCountResponse

router = MarginAPIRouter()

@router.get("/get_margin_types_count", response_model=GetMarginTypesCountResponse)
async def get_margin_types_count(request: Request):
    db_session = request.state.db_session
    tenant_entity_id = request.state.current_tenant_entity_id
    request_dto = GetMarginTypesCountRequest(tenant_entity_id=tenant_entity_id)
    command = GetMarginTypesCount(request_dto=request_dto, db_session=db_session)
    result = await command.execute()
    return result
