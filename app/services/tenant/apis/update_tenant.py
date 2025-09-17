from starlette.requests import Request

from app.services.tenant.commands.update_tenant import UpdateTenant
from app.services.tenant.schemas.update_tenant_schema import (
    UpdateTenantRequest,
    UpdateTenantResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.put("/update_tenant", response_model=UpdateTenantResponse)
async def update_tenant(request: Request, request_dto: UpdateTenantRequest):
    db_session = request.state.db_session
    return await UpdateTenant(request_dto=request_dto, db_session=db_session).run()
