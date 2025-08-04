from app.constants.enums.tenant_enums import TenantUserOnboardingState
from app.extensions.base_schema import BaseSchema
from app.constants.enums.tenant_enums import TenantEntityUserState


class TenantEntityUserCreate(BaseSchema):
    user_id: int
    tenant_entity_id: int
    state: str | None = TenantEntityUserState.ACTIVE


class TenantEntityUserRead(BaseSchema):
    id: int
    user_id: int
    tenant_entity_id: int
    state: TenantEntityUserState



class TenantEntityUserUpdate(BaseSchema):
    id: int
    state: TenantEntityUserState
