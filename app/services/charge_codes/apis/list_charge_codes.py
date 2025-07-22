from utility_app.services.charge_codes.commands.list_charge_codes import ListChargeCodes
from utility_app.services.charge_codes.schemas.list_charge_codes import ListChargeCodesResponseDto, \
    ListChargeCodesRequestDto

from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter

router = ChargeCodeAPIRouter()


@router.post("/list_charge_codes", response_model=ListChargeCodesResponseDto)
async def list_charge_codes(request_dto: ListChargeCodesRequestDto):
    return await ListChargeCodes(request_dto).run()
