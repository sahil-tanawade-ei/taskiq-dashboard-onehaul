from fastapi import Request

from app.db.transaction import transaction
from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.setup_totp_auth_configuration import SetupTotpAuthConfiguration
from app.services.auth.schemas.setup_totp_auth_configuration import (
    SetupTotpAuthConfigurationRequest,
    SetupTotpAuthConfigurationResponse,
)

router = AuthApiRouter()


@router.post("/setup_tenant_user_totp_auth", response_model=SetupTotpAuthConfigurationResponse)
async def setup_tenant_user_totp_auth(request: Request):
    db_session = request.state.db_session
    async with transaction(db_session):
        user_id = request.state.user_id

        tenant_name = request.state.current_tenant.tenant_name

        dto = SetupTotpAuthConfigurationRequest(user_id=user_id, tenant_name=tenant_name)

        command = SetupTotpAuthConfiguration(dto, db_session)

        response = await command.run()

        return response
