from starlette.requests import Request

from app.db.transaction import transaction
from app.services.margins.commands.create_margin_scope import CreateMarginScope
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.create_margin_scope import (
    CreateMarginScopeRequest,
    CreateMarginScopeResponse,
)

router = MarginAPIRouter()

@router.post("/create_margin_scope", response_model=CreateMarginScopeResponse)
async def create_margin_scope(request: Request, request_dto: CreateMarginScopeRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateMarginScope(request=request, request_dto=request_dto, db_session=db_session)
        margin_read = await command.execute()
        return CreateMarginScopeResponse(id=margin_read.id, margin=margin_read)

