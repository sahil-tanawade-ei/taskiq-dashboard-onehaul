from starlette.requests import Request

from app.services.tenant.commands.create_tenant_entity import CreateTenantEntity
from app.services.tenant.schemas.create_tenant_entity import (
    CreateTenantEntityRequest,
    CreateTenantEntityResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/create_tenant_entity", response_model=CreateTenantEntityResponse)
async def create_tenant_entity(
        request: Request,
        request_dto: CreateTenantEntityRequest
):
    db_session = request.state.db_session
    request_dto.tenant_id = request.state.current_tenant.id
    result = await CreateTenantEntity(request_dto=request_dto, db_session=db_session).execute()
    return result
