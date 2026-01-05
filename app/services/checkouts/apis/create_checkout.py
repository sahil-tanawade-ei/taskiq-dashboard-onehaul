from starlette.requests import Request

from app.db.transaction import transaction
from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.create_checkout import CreateCheckout
from app.services.checkouts.schemas.create_checkout import (
    CreateCheckoutRequest,
    CreateCheckoutResponse,
)

router = CheckoutApiRouter()


@router.post("/create_checkout", response_model=CreateCheckoutResponse)
async def create_checkout(request: Request, request_dto: CreateCheckoutRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateCheckout(request=request, db_session=db_session, request_dto=request_dto)
        return await command.run()
