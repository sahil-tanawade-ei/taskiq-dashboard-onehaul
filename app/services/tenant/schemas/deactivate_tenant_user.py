from app.extensions.base_schema import BaseSchema


class DeactivateTenantUserRequestDto(BaseSchema):
    tenant_user_id: int


class DeactivateTenantUserResponseDto(BaseSchema):
    tenant_user_id: int
    message: str = "Tenant user has been deactivated successfully."
