from fastapi import Depends
from starlette.requests import Request

from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.get_tenant_charge_code import GetTenantChargeCode
from app.services.charge_codes.schemas.get_tenant_charge_code_schema import (
    GetTenantChargeCodeRequest,
    GetTenantChargeCodeResponse,
)

router = ChargeCodeAPIRouter()

@router.get("/get_tenant_charge_code", response_model=GetTenantChargeCodeResponse)
async def get_tenant_charge_code(request: Request, request_dto: GetTenantChargeCodeRequest = Depends()):
    db_session = request.state.db_session
    request_dto = GetTenantChargeCodeRequest(id = request_dto.id)
    response = await GetTenantChargeCode(request_dto=request_dto, db_session=db_session).run()
    return response
