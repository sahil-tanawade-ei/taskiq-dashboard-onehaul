from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.update_checkout_service_charge import UpdateCheckoutServiceCharge
from app.services.checkouts.schemas.update_checkout_service_charge import UpdateCheckoutServiceChargeResponse, \
    UpdateCheckoutServiceChargeRequest

router = CheckoutApiRouter()


@router.put("/update_checkout_service_charge", response_model=UpdateCheckoutServiceChargeResponse)
async def update_checkout_service_charge(
        request: Request, request_dto: UpdateCheckoutServiceChargeRequest
) -> UpdateCheckoutServiceChargeResponse:
    db_session = request.state.db_session

    command = UpdateCheckoutServiceCharge(db_session=db_session, request_dto=request_dto)
    return await command.run()
