from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.commands.update_tenant_user import UpdateTenantUser
from app.services.tenant.schemas.update_tenant_user import (
    UpdateTenantUserRequestDto,
    UpdateTenantUserResponseDto,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.put("/update_tenant_user", response_model=UpdateTenantUserResponseDto)
async def update_tenant_user(request: Request, request_dto: UpdateTenantUserRequestDto):
    db_session = request.state.db_session
    async with transaction(db_session):
        update_tenant_user_service = UpdateTenantUser(request_dto=request_dto, db_session=db_session)
        response = await update_tenant_user_service.execute()
        return response
