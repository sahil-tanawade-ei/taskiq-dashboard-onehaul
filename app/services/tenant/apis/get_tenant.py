from fastapi import Depends
from starlette.requests import Request

from app.services.tenant.commands.get_tenant import GetTenant
from app.services.tenant.schemas.get_tenant import GetTenantRequest, GetTenantResponse
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.get("/get_tenant", response_model=GetTenantResponse)
async def get_tenant(request: Request, request_dto: GetTenantRequest = Depends()):
    db_session = request.state.db_session
    return await GetTenant(request_dto=request_dto, db_session=db_session).run()
