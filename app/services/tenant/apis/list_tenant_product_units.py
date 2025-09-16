from starlette.requests import Request

from app.services.tenant.commands.list_tenant_product_units import ListTenantProductUnits
from app.services.tenant.schemas.list_tenant_product_units_schema import (
    ListTenantProductUnitsResponse,
    ListTenantProductUnitsRequest,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/list_tenant_product_units", response_model=ListTenantProductUnitsResponse)
async def list_tenant_product_units(request: Request, request_dto: ListTenantProductUnitsRequest):

    db_session = request.state.db_session
    tenant_id = request.state.current_tenant.id

    request_dto.filters.tenant_id = tenant_id

    return await ListTenantProductUnits(request_dto, db_session).execute()
