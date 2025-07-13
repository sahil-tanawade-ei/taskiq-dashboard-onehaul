from starlette.requests import Request

from app.services.tenant.commands.deactivate_tenant_user import DeactivateTenantUser
from app.services.tenant.schemas.deactivate_tenant_user import (
    DeactivateTenantUserRequestDto,
    DeactivateTenantUserResponseDto,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.patch("/deactivate_tenant_user", response_model=DeactivateTenantUserResponseDto)
async def deactivate_tenant_user(request: Request, request_dto: DeactivateTenantUserRequestDto):
    db_session = request.state.db_session

    try:
        command = DeactivateTenantUser(request_dto=request_dto, db_session=db_session)
        command_response = await command.execute()

        response = DeactivateTenantUserResponseDto(
            tenant_user_id=command_response["tenant_user_id"],
            message="Tenant user has been deactivated successfully."
        )

        await db_session.commit()

        return response
    except Exception:
        await db_session.rollback()
        raise
