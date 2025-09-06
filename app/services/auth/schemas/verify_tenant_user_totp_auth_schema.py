from app.extensions.base_schema import BaseSchema


class VerifyTenantUserTotpAuthRequest(BaseSchema):
    totp: str | None = None
    id: int | None = None


class VerifyTenantUserTotpAuthResponse(BaseSchema):
    verified: bool = True