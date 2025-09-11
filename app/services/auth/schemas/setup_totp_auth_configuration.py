from app.extensions.base_schema import BaseSchema


class SetupTotpAuthConfigurationRequest(BaseSchema):
    user_id: int
    tenant_name: str | None = None
    pass


class SetupTotpAuthConfigurationResponse(BaseSchema):
    base64_qr_image_string: str
    id: int
    totp_key: str
