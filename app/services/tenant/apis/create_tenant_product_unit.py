from starlette.requests import Request

from app.services.tenant.tenant_api_router import TenantApiRouter
from app.services.tenant.commands.create_tenant_product_units import CreateTenantProductUnits
from app.services.tenant.schemas.create_tenant_product_units_schema import (
    CreateTenantProductUnitsRequest,
    CreateTenantProductUnitsResponse,
)

router = TenantApiRouter()

@router.post("/create_tenant_product_unit", response_model=CreateTenantProductUnitsResponse)
async def create_tenant_product_unit(
    request: Request,
    request_dto: CreateTenantProductUnitsRequest
):
    db_session = request.state.db_session
    request_dto.tenant_id = request.state.current_tenant.id
    result = await CreateTenantProductUnits(request_dto, db_session).execute()
    return result
