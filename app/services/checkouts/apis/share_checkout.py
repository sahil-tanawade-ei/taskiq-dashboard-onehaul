from starlette.requests import Request

from app.db.transaction import transaction
from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.share_checkout import ShareCheckout
from app.services.checkouts.schemas.share_checkout import (
    ShareCheckoutRequest,
    ShareCheckoutResponse,
)

router = CheckoutApiRouter()


@router.post("/share_checkout", response_model=ShareCheckoutResponse)
async def share_checkout(request: Request, request_dto: ShareCheckoutRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = ShareCheckout(
            request=request, db_session=request.state.db_session, request_dto=request_dto
        )
        response = await command.run()
        return response
