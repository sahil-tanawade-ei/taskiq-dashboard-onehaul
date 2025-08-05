from fastapi import Query
from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.schemas.get_tenant_user_functional_mapping import (
    GetTenantUserFunctionalMappingRequest,
    GetTenantUserFunctionalMappingResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()
from app.services.tenant.commands.get_tenant_user_functional_mapping import (
    GetTenantUserFunctionalMapping,
)


@router.get("/get_tenant_user_functional_mapping", response_model= GetTenantUserFunctionalMappingResponse)
async def create_tenant_user_functional_mapping(request: Request, tenant_user_id: int = Query(...)):
    db_session = request.state.db_session

    async with transaction(db_session):
        request_dto = GetTenantUserFunctionalMappingRequest(tenant_user_id=tenant_user_id)
        command = GetTenantUserFunctionalMapping(request_dto=request_dto, db_session=db_session)
        return await command.run()
