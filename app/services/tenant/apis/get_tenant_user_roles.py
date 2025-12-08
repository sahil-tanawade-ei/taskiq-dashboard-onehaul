from fastapi import Query
from starlette.requests import Request

from app.constants.enums.global_enums import PlatformModes
from app.services.tenant.commands.get_tenant_user_roles import GetTenantUserRoles
from app.services.tenant.schemas.get_tenant_user_roles import GetTenantUserRolesResponse, GetTenantUserRolesRequest
from app.services.tenant.schemas.tenant_user_role import TenantUserRoleReadSummary
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.get("/get_tenant_user_roles", response_model=GetTenantUserRolesResponse)
async def get_tenant_user_roles(
        request: Request, tenant_user_id: int = Query(..., description="ID of the tenant user"),
        platform_mode: PlatformModes = Query(PlatformModes.ADMIN_CENTER, description="Platform mode")
):
    db_session = request.state.db_session
    request_dto = GetTenantUserRolesRequest(
        tenant_user_id=tenant_user_id,
        platform_mode=platform_mode
    )
    return await GetTenantUserRoles(db_session=db_session, request_dto=request_dto).run()
