from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.commands.create_tenant_user import CreateTenantUser
from app.services.tenant.schemas.create_tenant_user import (
    CreateTenantUserRequestDto,
    CreateTenantUserResponseDto,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/create_tenant_user", response_model=CreateTenantUserResponseDto)
async def create_tenant_user(request: Request, request_dto: CreateTenantUserRequestDto):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = CreateTenantUser(request_dto=request_dto, request=request, db_session=db_session)
        command_response = await command.execute()
        response = CreateTenantUserResponseDto(
            success=True,
            message="Tenant user created successfully",
            tenant_user_id=command_response["id"]
        )
        return response
