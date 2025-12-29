from fastapi import Query
from starlette.requests import Request

from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.get_checkout import GetCheckout
from app.services.checkouts.schemas.get_checkout import GetCheckoutResponse, GetCheckoutRequest

router = CheckoutApiRouter()


@router.get("/get_checkout", response_model=GetCheckoutResponse)
async def get_checkout(request: Request, reference_id: str = Query(...)):
    db_session = request.state.db_session

    dto = GetCheckoutRequest.model_validate({"reference_id": reference_id})

    return await GetCheckout(db_session=db_session, request_dto=dto).run()
