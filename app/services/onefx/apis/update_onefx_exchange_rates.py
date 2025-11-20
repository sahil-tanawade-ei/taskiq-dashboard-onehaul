from starlette.requests import Request

from app.services.onefx.commands.update_onefx_exchange_rates import UpdateOnefxExchangeRates
from app.services.onefx.onefx_api_router import OnefxApiRouter

router = OnefxApiRouter()

@router.post("/update_onefx_exchange_rates")
async def update_onefx_exchange_rates(request: Request):
    db_session = request.state.db_session

    UpdateOnefxExchangeRates.delay({})

    return {
        "status": "success",
        "message": "OneFX exchange rates update scheduled successfully."
    }

