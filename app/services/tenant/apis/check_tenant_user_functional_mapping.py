from fastapi import Query
from starlette.requests import Request

from app.services.tenant.commands.check_tenant_user_functional_mapping import (
    CheckTenantUserFunctionalMapping,
)
from app.services.tenant.schemas.check_tenant_user_functional_mapping import (
    CheckTenantUserFunctionalMappingRequest,
    CheckTenantUserFunctionalMappingResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.get("/check_tenant_user_functional_mapping", response_model=CheckTenantUserFunctionalMappingResponse)
async def check_tenant_user_functional_mapping(
        request: Request,
        tenant_user_id: int = Query(..., description="Tenant user ID"),
        tenant_entity_id: int = Query(..., description="Tenant entity ID"),
        tenant_entity_branch_id: int | None = Query(None, description="Tenant entity branch ID"),
        tenant_product_unit_id: int | None = Query(None, description="Tenant product unit ID"),
):
    db_session = request.state.db_session

    request_dto = CheckTenantUserFunctionalMappingRequest.model_validate(
        {
            "tenant_user_id": tenant_user_id,
            "tenant_entity_id": tenant_entity_id,
            "tenant_entity_branch_id": tenant_entity_branch_id,
            "tenant_product_unit_id": tenant_product_unit_id,
        }
    )

    command = CheckTenantUserFunctionalMapping(db_session=db_session, request_dto=request_dto)

    return await command.run()
