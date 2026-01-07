from fastapi import Query
from starlette.requests import Request

from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.schemas.get_checkout_exchange_rates import GetCheckoutExchangeRatesRequest, \
    GetCheckoutExchangeRatesResponse
from app.services.checkouts.commands.get_checkout_exchange_rates import GetCheckoutExchangeRates

router = CheckoutApiRouter()


@router.get("/get_checkout_exchange_rates", response_model=GetCheckoutExchangeRatesResponse)
async def get_checkout_exchange_rates(
        request: Request,
        reference_id: str = Query(...)
) -> GetCheckoutExchangeRatesResponse:
    db_session = request.state.db_session

    dto = GetCheckoutExchangeRatesRequest.model_validate({"reference_id": reference_id, })

    return await GetCheckoutExchangeRates(db_session=db_session, request_dto=dto).run()
