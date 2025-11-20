from fastapi import Query
from utility_app.services.onefx.commands.get_onefx_exchange_rates import GetOnefxExchangeRates
from utility_app.services.onefx.schemas.get_onefx_exchange_rates import (
    GetOnefxExchangeRatesResponse,
    GetOnefxExchangeRatesRequest,
)

from app.services.onefx.onefx_api_router import OnefxApiRouter

router = OnefxApiRouter()


@router.get("/get_onefx_exchange_rates", response_model=GetOnefxExchangeRatesResponse)
async def get_onefx_exchange_rates(
        from_currency: str = Query(...),
        to_currency: str | None = Query(None),
):
    request_dto = GetOnefxExchangeRatesRequest(
        from_currency=from_currency,
        to_currency=to_currency
    )
    return await GetOnefxExchangeRates(request_dto=request_dto).run()
