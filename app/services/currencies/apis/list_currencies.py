from utility_app.services.currencies.commands.list_currencies import ListCurrencies
from utility_app.services.currencies.schemas.list_currencies import ListCurrenciesResponseDto, ListCurrenciesRequestDto
from app.services.currencies.currency_api_router import CurrencyApiRouter

router = CurrencyApiRouter()


@router.post("/list_currencies", response_model=ListCurrenciesResponseDto)
async def list_currencies(request_dto: ListCurrenciesRequestDto):
    return await ListCurrencies(request_dto).run()
