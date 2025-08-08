from starlette.requests import Request

from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.list_tenant_charge_code_services import (
    ListTenantChargeCodeServices,
)
from app.services.charge_codes.schemas.list_tenant_charge_code_services import (
    ListTenantChargeCodeServicesRequest,
    ListTenantChargeCodeServicesResponse,
)

router = ChargeCodeAPIRouter()


@router.post('/list_tenant_charge_code_services', response_model=ListTenantChargeCodeServicesResponse)
async def list_tenant_charge_codes(request: Request, request_dto: ListTenantChargeCodeServicesRequest):
    return await ListTenantChargeCodeServices(request_dto=request_dto, db_session=request.state.db_session).run()
