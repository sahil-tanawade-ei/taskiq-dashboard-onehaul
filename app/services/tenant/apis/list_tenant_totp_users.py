from starlette.requests import Request

from app.services.tenant.commands.list_tenant_totp_users import ListTenantTotpUsers
from app.services.tenant.schemas.list_tenant_totp_users_schema import ListTenantTotpUsersResponse, ListTenantTotpUsersRequest
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/list_tenant_totp_users", response_model=ListTenantTotpUsersResponse)
async def list_tenant_totp_users(request: Request, request_dto: ListTenantTotpUsersRequest):

    db_session = request.state.db_session
    tenant_id = request.state.current_tenant.id
    filters = request_dto.filters
    filters.tenant_id = tenant_id
    request_dto.filters = filters
    breakpoint()
    return await ListTenantTotpUsers(request_dto, db_session).execute()
