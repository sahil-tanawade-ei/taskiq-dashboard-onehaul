from starlette.requests import Request

from app.db.transaction import transaction
from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.update_checkout_margin import UpdateCheckoutMargin
from app.services.checkouts.schemas.update_checkout_margin import (
    UpdateCheckoutMarginRequest,
    UpdateCheckoutMarginResponse,
)

router = CheckoutApiRouter()


@router.put("/update_checkout_margin", response_model=UpdateCheckoutMarginResponse)
async def update_checkout_margin(request: Request, request_dto: UpdateCheckoutMarginRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = UpdateCheckoutMargin(db_session=db_session, request_dto=request_dto)
        return await command.run()
