from fastapi import Query
from starlette.requests import Request

from app.services.tenant.tenant_api_router import TenantApiRouter
from app.services.tenant.commands.get_tenant_details import GetTenantDetails
from app.services.tenant.schemas.get_tenant_details_schema import (
    GetTenantDetailsRequest,
    GetTenantDetailsResponse,
)

router = TenantApiRouter()

@router.get("/get_tenant_details", response_model=GetTenantDetailsResponse)
async def get_tenant_details(
    request: Request,
    include_entities: bool = Query(False),
    include_branches: bool = Query(False),
    include_product_seats: bool = Query(False),
    include_address: bool = Query(False)
):
    db_session = request.state.db_session
    tenant_id = request.state.current_tenant_user['tenant_id']
    request_dto = GetTenantDetailsRequest(
        id=tenant_id,
        include_entities=include_entities,
        include_branches=include_branches,
        include_product_seats=include_product_seats,
        include_address=include_address,
    )
    result = await GetTenantDetails(request_dto, db_session).execute()
    return result
