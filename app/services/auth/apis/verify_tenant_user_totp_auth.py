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
        request_dto.tenant_user_id = request.state.current_tenant_user['id']
        request_dto.session_id = request.state.session_id

        request_dto.user_id = request.state.user_id

        dto = VerifyTenantUserTotpAuthRequest.model_validate(request_dto)

        command = VerifyTenantUserTotpAuth(dto, db_session)

        response = await command.run()

        response_dict = response.model_dump() if hasattr(response, 'model_dump') else dict(response)

        return VerifyTenantUserTotpAuthResponse.model_validate(response_dict)
