from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.commands.update_tenant_user_functional_mapping import (
    UpdateTenantUserFunctionalMapping,
)
from app.services.tenant.schemas.update_tenant_user_functional_mapping import (
    UpdateTenantUserFunctionalMappingRequest,
    UpdateTenantUserFunctionalMappingResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.patch("/update_tenant_user_functional_mapping", response_model=UpdateTenantUserFunctionalMappingResponse)
async def update_tenant_user_functional_mapping(request: Request,
                                                request_dto: UpdateTenantUserFunctionalMappingRequest):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = UpdateTenantUserFunctionalMapping(request=request, request_dto=request_dto, db_session=db_session)

        return await command.run()
