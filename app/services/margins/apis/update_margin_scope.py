from starlette.requests import Request

from app.db.transaction import transaction
from app.services.margins.commands.update_margin_scope import UpdateMarginScope
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.update_margin_scope import (
    UpdateMarginScopeRequest,
    UpdateMarginScopeResponse,
)

router = MarginAPIRouter()

@router.put("/update_margin_scope", response_model=UpdateMarginScopeResponse)
async def update_margin_scope(request: Request, request_dto: UpdateMarginScopeRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = UpdateMarginScope(request_dto=request_dto, db_session=db_session)
        margin_read = await command.execute()
        return UpdateMarginScopeResponse(margin=margin_read)

