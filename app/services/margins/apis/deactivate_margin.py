from starlette.requests import Request

from app.db.transaction import transaction
from app.services.margins.commands.deactivate_margin import DeactivateMargin
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.deactivate_margin import (
    DeactivateMarginRequest,
    DeactivateMarginResponse,
)

router = MarginAPIRouter()

@router.put("/deactivate_margin", response_model=DeactivateMarginResponse)
async def deactivate_margin(request: Request, request_dto: DeactivateMarginRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = DeactivateMargin(request_dto=request_dto, db_session=db_session)
        margin_read = await command.execute()
        return DeactivateMarginResponse(margin=margin_read)

