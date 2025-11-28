from starlette.requests import Request

from app.db.transaction import transaction
from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.update_tenant_charge_code import (
    UpdateTenantChargeCode,
)
from app.services.charge_codes.schemas.update_tenant_charge_code_schema import (
    UpdateTenantChargeCodeRequest,
    UpdateTenantChargeCodeResponse,
)

router = ChargeCodeAPIRouter()


@router.post("/update_tenant_charge_code", response_model=UpdateTenantChargeCodeResponse)
async def update_tenant_charge_code(request: Request, request_dto: UpdateTenantChargeCodeRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        request_dto.oh_tenant_id = request.state.current_tenant.oh_tenant_id
        command = UpdateTenantChargeCode(request_dto=request_dto, db_session=db_session)
        return await command.run()

