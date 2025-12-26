from fastapi import Query
from starlette.requests import Request

from app.services.onefx.commands.get_tenant_onefx_exchange_rate import GetTenantOnefxExchangeRate
from app.services.onefx.onefx_api_router import OnefxApiRouter
from app.services.onefx.schemas.get_tenant_onefx_exchange_rate import (
    GetTenantOnefxExchangeRateRequest,
    GetTenantOnefxExchangeRateResponse,
)

router = OnefxApiRouter()


@router.get("/get_tenant_onefx_exchange_rate", response_model=GetTenantOnefxExchangeRateResponse | None)
async def get_onefx_exchange_rates(
        request: Request,
        from_currency: str = Query(...),
        to_currency: str = Query(...),
):
    db_session = request.state.db_session

    request_dto = GetTenantOnefxExchangeRateRequest(
        from_currency=from_currency,
        to_currency=to_currency
    )

    return await GetTenantOnefxExchangeRate(
        request_dto=request_dto, db_session=db_session
    ).run()
