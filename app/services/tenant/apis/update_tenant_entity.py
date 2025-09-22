from starlette.requests import Request

from app.services.tenant.commands.update_tenant_entity import UpdateTenantEntity
from app.services.tenant.schemas.update_tenant_entity_schema import (
    UpdateTenantEntityRequest,
    UpdateTenantEntityResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()

@router.put("/update_tenant_entity", response_model=UpdateTenantEntityResponse)
async def update_tenant_entity(
    request: Request,
    request_dto: UpdateTenantEntityRequest
):
    db_session = request.state.db_session
    result = await UpdateTenantEntity(request_dto, db_session).execute()
    return result
