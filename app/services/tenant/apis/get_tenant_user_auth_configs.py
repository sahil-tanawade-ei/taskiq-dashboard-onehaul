from fastapi import Query
from starlette.requests import Request

from app.services.tenant.tenant_api_router import TenantApiRouter
from app.services.tenant.commands.get_tenant_user_auth_configs import GetTenantUserAuthConfigsCommand
from app.services.tenant.schemas.get_tenant_user_auth_configs import (
    GetTenantUserAuthConfigsRequest,
    GetTenantUserAuthConfigsResponse,
)

router = TenantApiRouter()


@router.get("/get_tenant_user_auth_configs", response_model=GetTenantUserAuthConfigsResponse)
async def get_tenant_user_auth_configs(
        request: Request
):
    db_session = request.state.db_session

    tenant_user_id = request.state.current_tenant_user['id']
    tenant_id = request.state.current_tenant.id

    request_dto = GetTenantUserAuthConfigsRequest(tenant_user_id=tenant_user_id, tenant_id=tenant_id)

    command = GetTenantUserAuthConfigsCommand(request_dto, db_session)
    result = await command.run()

    return result
