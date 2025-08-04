from app.extensions.base_schema import BaseSchema
from app.constants.enums.tenant_enums import TenantEntityUserState


class RequestTenantEntityUserDto(BaseSchema):
    tenant_entity_id: int
    user_id: int
    state: str | None = TenantEntityUserState.ACTIVE


class ResponseTenantEntityUserDto(BaseSchema):
    id: int
    tenant_entity_id: int
    user_id: int
    state: TenantEntityUserState
