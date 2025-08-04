from starlette.requests import Request

from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.list_tenant_charge_codes import ListTenantChargeCodes
from app.services.charge_codes.schemas.list_tenant_charge_codes import (
    ListTenantChargeCodesRequestDto,
    ListTenantChargeCodesResponseDto,
)

router = ChargeCodeAPIRouter()


@router.post('/list_tenant_charge_codes', response_model=ListTenantChargeCodesResponseDto)
async def list_tenant_charge_codes(request: Request, request_dto: ListTenantChargeCodesRequestDto):
    return await ListTenantChargeCodes(request_dto=request_dto, db_session=request.state.db_session).run()
