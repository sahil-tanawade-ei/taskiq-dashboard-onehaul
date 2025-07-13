from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.services.tenant.commands.list_tenant_users import ListTenantUsers
from app.services.tenant.schemas.list_tenant_users import (
    ListTenantUsersRequestDto,
    ListTenantUsersResponseDto,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/list_tenant_users", response_model=ListTenantUsersResponseDto)
async def list_tenant_users(request: Request, request_dto: ListTenantUsersRequestDto):
    db_session = request.state.db_session
    return await ListTenantUsers(request_dto, db_session).execute()
