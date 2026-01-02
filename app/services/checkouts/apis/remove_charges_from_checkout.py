from starlette.requests import Request

from app.db.transaction import transaction
from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.remove_charges_from_checkout import RemoveChargesFromCheckout
from app.services.checkouts.schemas.remove_charges_from_checkout import (
    RemoveChargesFromCheckoutRequest,
    RemoveChargesFromCheckoutResponse,
)

router = CheckoutApiRouter()


@router.post("/remove_charges_from_checkout", response_model=RemoveChargesFromCheckoutResponse)
async def remove_charges_from_checkout(request: Request, request_dto: RemoveChargesFromCheckoutRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = RemoveChargesFromCheckout(db_session=db_session, request_dto=request_dto)
        response_dto = await command.run()
        return response_dto
