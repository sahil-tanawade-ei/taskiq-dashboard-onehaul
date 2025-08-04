from starlette.requests import Request

from app.db.transaction import transaction

from app.services.tenant.schemas.deactivate_tenant_entity_user import (RequestDeactivateTenantEntityUserDto, ResponseDeactivateTenantEntityUserDto)


from app.services.tenant.tenant_api_router import TenantApiRouter
from app.services.tenant.commands.deactivate_tenant_entity_user import DeactivateTenantEntityUser

router = TenantApiRouter()


@router.post("/deactivate_tenant_entity_user", response_model=ResponseDeactivateTenantEntityUserDto)
async def deactivate_tenant_entity_user(request: Request, request_dto: RequestDeactivateTenantEntityUserDto):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = DeactivateTenantEntityUser(request_dto=request_dto, db_session=db_session)

        command_response = await command.execute()

        return ResponseDeactivateTenantEntityUserDto(**command_response.to_dict())

