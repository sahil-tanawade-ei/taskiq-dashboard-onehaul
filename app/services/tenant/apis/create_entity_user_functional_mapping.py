from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.schemas.create_tenant_entity_user import (RequestTenantEntityUserDto,
                                                                   ResponseTenantEntityUserDto)

from app.services.tenant.tenant_api_router import TenantApiRouter
from app.services.tenant.commands.create_tenant_entity_user import CreateTenantEntityUser

router = TenantApiRouter()


@router.post("/create_entity_user_functional_mapping", response_model=ResponseTenantEntityUserDto)
async def create_entity_user_functional_mapping(request: Request, request_dto: RequestTenantEntityUserDto):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = CreateTenantEntityUser(request_dto=request_dto, db_session=db_session)

        command_response = await command.execute()

        return ResponseTenantEntityUserDto(**command_response.to_dict())
