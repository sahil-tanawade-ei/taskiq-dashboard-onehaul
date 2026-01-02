from starlette.requests import Request

from app.db.transaction import transaction
from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.update_checkout import UpdateCheckout
from app.services.checkouts.schemas.update_checkout import (
    UpdateCheckoutRequest,
    UpdateCheckoutResponse,
)

router = CheckoutApiRouter()


@router.put("/update_checkout", response_model=UpdateCheckoutResponse)
async def create_checkout(request: Request, request_dto: UpdateCheckoutRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = UpdateCheckout(db_session=db_session, request_dto=request_dto)
        return await command.run()
