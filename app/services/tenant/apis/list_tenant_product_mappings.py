from starlette.requests import Request

from app.services.tenant.commands.list_tenant_product_mappings import ListTenantProductMappings
from app.services.tenant.schemas.list_tenant_product_mapping_schema import (
    ListTenantProductMappingResponse,
    ListTenantProductMappingRequest,
    AllowedFilterFields
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/list_tenant_product_mappings", response_model=ListTenantProductMappingResponse)
async def list_tenant_product_mappings(request: Request, request_dto: ListTenantProductMappingRequest):

    db_session = request.state.db_session
    tenant_id = request.state.current_tenant.id

    request_dto.filters.tenant_id = tenant_id

    return await ListTenantProductMappings(request_dto, db_session).execute()
