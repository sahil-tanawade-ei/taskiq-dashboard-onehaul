from utility_app.services.currencies.commands.search_typesense_currencies import (
    SearchTypesenseCurrencies,
)
from utility_app.services.currencies.schemas.search_typesense_currencies import (
    SearchTypeSenseCurrenciesRequest,
    SearchTypeSenseCurrenciesResponse,
)

from app.services.currencies.currency_api_router import CurrencyApiRouter

router = CurrencyApiRouter()

@router.post('/search_typesense_currencies', response_model=SearchTypeSenseCurrenciesResponse)
def search_typesense_currencies(request_dto: SearchTypeSenseCurrenciesRequest):
    return SearchTypesenseCurrencies(request_dto).run()
