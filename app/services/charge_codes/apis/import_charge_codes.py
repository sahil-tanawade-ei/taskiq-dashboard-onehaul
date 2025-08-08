from starlette.requests import Request

from app.db.transaction import transaction
from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.import_charge_codes_from_utility import (
    ImportChargeCodesFromUtility,
)
from app.services.charge_codes.schemas.import_charge_codes_from_utility import (
    ImportChargeCodesFromUtilityResponse,
)

router = ChargeCodeAPIRouter()

@router.post("/import_charge_codes", response_model=ImportChargeCodesFromUtilityResponse)
async def import_currencies_from_utility(request: Request):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = ImportChargeCodesFromUtility(db_session=db_session)
        return await command.run()
