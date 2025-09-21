from utility_app.services.operators.commands.search_typesense_operators import (
    SearchTypesenseOperatorsShippingLine,
)
from utility_app.services.operators.schemas.search_typesense_operators import (
    SearchTypeSenseOperatorsResponse,
    SearchTypeSenseOperatorsShippingLineRequest,
)

from app.services.currencies.currency_api_router import CurrencyApiRouter

router = CurrencyApiRouter()

@router.post('/search_typesense_shippinglines', response_model=SearchTypeSenseOperatorsResponse)
def search_typesense_operators_shippinglines(request_dto: SearchTypeSenseOperatorsShippingLineRequest):
    return SearchTypesenseOperatorsShippingLine(request_dto).run()
