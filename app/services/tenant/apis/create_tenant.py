from starlette.requests import Request

from app.services.tenant.commands.create_tenant import CreateTenant
from app.services.tenant.schemas.create_tenant_schema import (
    CreateTenantRequest,
    CreateTenantResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/create_tenant", response_model=CreateTenantResponse)
async def create_tenant(request: Request, request_dto: CreateTenantRequest):
    db_session = request.state.db_session
    return await CreateTenant(request_dto=request_dto, db_session=db_session).execute()
