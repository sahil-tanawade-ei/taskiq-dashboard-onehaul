from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.commands.deactivate_tenant_entity_user import DeactivateTenantEntityUser
from app.services.tenant.schemas.deactivate_tenant_entity_user import (
    DeactivateTenantEntityUserRequest,
    DeactivateTenantEntityUserResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.patch("/deactivate_tenant_entity_user", response_model=DeactivateTenantEntityUserResponse)
async def deactivate_tenant_entity_user(request: Request, request_dto: DeactivateTenantEntityUserRequest):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = DeactivateTenantEntityUser(request_dto=request_dto, db_session=db_session)

        return await command.run()
