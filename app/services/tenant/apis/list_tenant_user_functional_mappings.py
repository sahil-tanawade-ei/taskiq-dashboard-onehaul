from app.services.tenant.models import tenant_entity
from fastapi import Request

from app.services.tenant.commands.list_tenant_user_functional_mappings import ListTenantUserFunctionalMappings
from app.services.tenant.schemas.list_tenant_user_functional_mappings import (
    ListTenantUserFunctionalMappingsRequestDto,
    ListTenantUserFunctionalMappingsResponseDto,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/list_tenant_user_functional_mappings", response_model=ListTenantUserFunctionalMappingsResponseDto)
async def list_tenant_user_functional_mappings(
    request: Request, request_dto: ListTenantUserFunctionalMappingsRequestDto
) -> ListTenantUserFunctionalMappingsResponseDto:
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    return await ListTenantUserFunctionalMappings(request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id).execute()
