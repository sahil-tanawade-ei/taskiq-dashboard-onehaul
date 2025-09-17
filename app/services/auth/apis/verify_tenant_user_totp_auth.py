from fastapi import Request

from app.db.transaction import transaction
from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.verify_tenant_user_totp_auth import VerifyTenantUserTotpAuth
from app.services.auth.schemas.verify_tenant_user_totp_auth_schema import (
    VerifyTenantUserTotpAuthRequest,
    VerifyTenantUserTotpAuthResponse,
)

router = AuthApiRouter()


@router.post("/verify_tenant_user_totp_auth", response_model=VerifyTenantUserTotpAuthResponse)
async def verify_tenant_user_totp_auth(request: Request, request_dto: VerifyTenantUserTotpAuthRequest):
    db_session = request.state.db_session
    async with transaction(db_session):
        tenant_user_id = request.state.current_tenant_user['id']

        request_dto.tenant_user_id = tenant_user_id
        dto = VerifyTenantUserTotpAuthRequest.model_validate(request_dto)
        dto.session_id = request.state.session_id
        command = VerifyTenantUserTotpAuth(dto, db_session)

        response = await command.run()

        return response
