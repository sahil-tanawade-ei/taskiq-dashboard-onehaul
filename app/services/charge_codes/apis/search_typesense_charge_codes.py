from utility_app.services.charge_codes.commands.search_typesense_chargecodes import (
    SearchTypesenseChargeCodes,
)
from utility_app.services.charge_codes.schemas.search_typesense_chargecodes import (
    SearchTypeSenseChargeCodesRequest,
    SearchTypeSenseChargeCodesResponse,
)

from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter

router = ChargeCodeAPIRouter()

@router.post('/search_typesense_chargecodes', response_model=SearchTypeSenseChargeCodesResponse)
def search_typesense_chargecodes(request_dto: SearchTypeSenseChargeCodesRequest):
    return SearchTypesenseChargeCodes(request_dto).run()
