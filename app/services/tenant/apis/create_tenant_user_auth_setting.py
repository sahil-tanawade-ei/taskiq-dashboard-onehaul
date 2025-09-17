from fastapi import Request

from app.db.transaction import transaction
from app.services.tenant.commands.create_tenant_user_auth_setting import CreateTenantUserAuthSetting
from app.services.tenant.schemas.create_tenant_user_auth_setting_schema import (
    CreateTenantUserAuthSettingRequest,
    CreateTenantUserAuthSettingResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/create_tenant_user_auth_setting", response_model=CreateTenantUserAuthSettingResponse)
async def create_tenant_user_auth_setting(request: Request,
                                          request_dto: CreateTenantUserAuthSettingRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        create_auth = CreateTenantUserAuthSetting(request_dto=request_dto, db_session=db_session)

        response = await create_auth.run()
        return response
