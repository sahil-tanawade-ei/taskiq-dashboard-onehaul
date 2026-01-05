from starlette.requests import Request

from app.db.transaction import transaction
from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.add_charges_to_checkout import AddChargesToCheckout
from app.services.checkouts.schemas.add_charges_to_checkout import (
    AddChargesToCheckoutRequest,
    AddChargesToCheckoutResponse,
)

router = CheckoutApiRouter()


@router.post("/add_charges_to_checkout", response_model=AddChargesToCheckoutResponse)
async def add_charges_to_checkout(
        request: Request, request_dto: AddChargesToCheckoutRequest
) -> AddChargesToCheckoutResponse:
    db_session = request.state.db_session

    async with transaction(db_session):
        command = AddChargesToCheckout(db_session=db_session, request_dto=request_dto)
        return await command.run()
