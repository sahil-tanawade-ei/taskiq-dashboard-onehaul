from fastapi import Query
from starlette.requests import Request

from app.core.error_handler import AppNotFoundError
from app.services.tenant.commands.get_tenant_user import GetTenantUser
from app.services.tenant.schemas.get_tenant_user import GetTenantUserRequestDto
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.get("/get_tenant_user")
async def get_tenant_user(request: Request, tenant_user_id: int = Query()):
    db_session = request.state.db_session

    request_dto = GetTenantUserRequestDto(tenant_user_id=tenant_user_id)
    handler = GetTenantUser(request_dto, db_session)
    return await handler.execute()
