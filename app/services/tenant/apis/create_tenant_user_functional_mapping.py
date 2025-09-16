from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.commands.create_tenant_user_functional_mapping import (
    CreateTenantUserFunctionalMapping,
)
from app.services.tenant.schemas.create_tenant_user_functional_mapping import (
    CreateTenantUserFunctionalMappingRequest,
    CreateTenantUserFunctionalMappingResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/create_tenant_user_functional_mapping", response_model=CreateTenantUserFunctionalMappingResponse)
async def create_tenant_user_functional_mapping(request: Request, request_dto: CreateTenantUserFunctionalMappingRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        request_dto.tenant_id = request.state.current_tenant.id
        command = CreateTenantUserFunctionalMapping(request_dto=request_dto, db_session=db_session)
        return await command.run()
