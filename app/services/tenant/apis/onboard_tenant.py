from starlette.requests import Request

from app.services.tenant.commands.onboard_tenant import OnboardTenant
from app.services.tenant.schemas.onboard_tenant_schema import (
    OnboardTenantRequest,
    OnboardTenantResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/onboard_tenant_backend", response_model=OnboardTenantResponse)
async def onboard_tenant_backend(request: Request, request_dto: OnboardTenantRequest):
    db_session = request.state.db_session
    return await OnboardTenant(request_dto=request_dto, db_session=db_session).run()
