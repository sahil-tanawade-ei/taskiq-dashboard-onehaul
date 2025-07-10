from app.extensions.base_schema import BaseSchema


class GetTenantUserRequestDto(BaseSchema):
    tenant_user_id: int
