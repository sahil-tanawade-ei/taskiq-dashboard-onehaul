from app.constants.enums.tenant_enums import TenantEntityUserState
from app.extensions.base_schema import BaseSchema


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
