from starlette.requests import Request

from app.services.tenant.commands.update_tenant_product_seat_mapping import (
    UpdateTenantProductSeatMapping,
)
from app.services.tenant.schemas.update_tenant_product_seat_mapping_schema import (
    UpdateTenantProductSeatMappingRequest,
    UpdateTenantProductSeatMappingResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()

@router.put("/update_tenant_product_seat_mapping", response_model=UpdateTenantProductSeatMappingResponse)
async def update_tenant_product_seat_mapping(
    request: Request,
    request_dto: UpdateTenantProductSeatMappingRequest
):
    db_session = request.state.db_session
    result = await UpdateTenantProductSeatMapping(request_dto, db_session).execute()
    return result

