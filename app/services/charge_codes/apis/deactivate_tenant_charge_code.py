from starlette.requests import Request

from app.db.transaction import transaction
from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.deactivate_tenant_charge_code import (
    DeactivateTenantChargeCode,
)
from app.services.charge_codes.schemas.deativate_tenant_charge_code_schema import (
    DeactivateTenantChargeCodeRequest,
    DeactivateTenantChargeCodeResponse,
)

router = ChargeCodeAPIRouter()


@router.put("/deactivate_tenant_charge_code", response_model=DeactivateTenantChargeCodeResponse)
async def deactivate_tenant_charge_code(request: Request, request_dto: DeactivateTenantChargeCodeRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = DeactivateTenantChargeCode(db_session=db_session, request_dto=request_dto)
        return await command.run()

