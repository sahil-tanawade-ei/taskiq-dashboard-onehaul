from app.constants.enums.tenant_enums import TenantEntityUserState
from app.extensions.base_schema import BaseSchema


class RequestDeactivateTenantEntityUserDto(BaseSchema):
    id: int
    user_id: int
    tenant_entity_id: int

class ResponseDeactivateTenantEntityUserDto(BaseSchema):
    id: int
    state: TenantEntityUserState
