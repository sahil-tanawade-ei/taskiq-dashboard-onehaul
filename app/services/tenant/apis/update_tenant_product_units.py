from starlette.requests import Request

from app.services.tenant.tenant_api_router import TenantApiRouter
from app.services.tenant.commands.update_tenant_product_units import UpdateTenantProductUnits
from app.services.tenant.schemas.update_tenant_product_units_schema import (
    UpdateTenantProductUnitsRequest,
    UpdateTenantProductUnitsResponse,
)

router = TenantApiRouter()


@router.put("/update_tenant_product_units", response_model=UpdateTenantProductUnitsResponse)
async def update_tenant_product_units(
        request: Request,
        request_dto: UpdateTenantProductUnitsRequest
):
    db_session = request.state.db_session
    result = await UpdateTenantProductUnits(request_dto, db_session).execute()
    return result
