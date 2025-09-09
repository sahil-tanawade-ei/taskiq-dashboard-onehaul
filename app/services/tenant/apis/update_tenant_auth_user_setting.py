from fastapi import Request

from app.db.transaction import transaction
from app.services.tenant.commands.update_tenant_user_auth_setting import UpdateTenantUserAuthSetting
from app.services.tenant.schemas.update_tenant_user_auth_settings_schema import (
    UpdateTenantUserAuthSettingRequest,
    UpdateTenantUserAuthSettingResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.put("/update_tenant_user_auth_setting", response_model=UpdateTenantUserAuthSettingResponse)
async def update_tenant_user_auth_setting(request: Request,
                                          request_dto: UpdateTenantUserAuthSettingRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        update_auth = UpdateTenantUserAuthSetting(request_dto=request_dto, db_session=db_session)

        response = await update_auth.run()
        return response
