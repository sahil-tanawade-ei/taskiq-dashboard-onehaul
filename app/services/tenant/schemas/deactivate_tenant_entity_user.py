from app.constants.enums.tenant_enums import TenantEntityUserState
from app.extensions.base_schema import BaseSchema


class DeactivateTenantEntityUserRequest(BaseSchema):
    id: int


class DeactivateTenantEntityUserResponse(BaseSchema):
    id: int
    state: TenantEntityUserState
