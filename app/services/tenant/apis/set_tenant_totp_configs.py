from starlette.requests import Request

from app.services.tenant.commands.set_tenant_totp_configs import SetTenantTotpConfigs
from app.services.tenant.schemas.set_tenant_totp_configs_schema import (
    SetTenantTotpConfigsRequest,
    SetTenantTotpConfigsResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/set_tenant_totp_configs", response_model=SetTenantTotpConfigsResponse)
async def set_tenant_totp_configs(request: Request, request_dto: SetTenantTotpConfigsRequest):
    db_session = request.state.db_session
    request_dto.tenant_id = request.state.current_tenant_user['tenant_id']
    return await SetTenantTotpConfigs(request_dto=request_dto, db_session=db_session).run()
