from app.constants.enums.tenant_enums import TenantEntityUserState
from app.extensions.base_schema import BaseSchema


class CreateTenantEntityUserRequest(BaseSchema):
    tenant_entity_id: int
    user_id: int
    state: str = TenantEntityUserState.ACTIVE


class CreateTenantEntityUserResponse(BaseSchema):
    id: int
    tenant_entity_id: int
    user_id: int
    state: TenantEntityUserState
