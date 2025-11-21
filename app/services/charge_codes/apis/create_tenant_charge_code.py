from starlette.requests import Request

from app.db.transaction import transaction
from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.create_tenant_charge_code import CreateTenantChargeCode
from app.services.charge_codes.schemas.create_tenant_charge_code import (
    CreateTenantChargeCodeRequest,
    CreateTenantChargeCodeResponse,
)

router = ChargeCodeAPIRouter()


@router.post("/create_tenant_charge_code", response_model=CreateTenantChargeCodeResponse)
async def create_tenant_charge_code(request: Request, request_dto: CreateTenantChargeCodeRequest):
    db_session = request.state.db_session
    request_dto.created_by_id = request.state.user_id
    request_dto.oh_tenant_id = request.state.current_tenant.oh_tenant_id

    async with transaction(db_session):
        command = CreateTenantChargeCode(request_dto=request_dto, db_session=db_session)
        return await command.run()
