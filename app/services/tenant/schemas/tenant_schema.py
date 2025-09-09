from datetime import datetime

from app.constants.enums.tenant_enums import TenantState
from app.extensions.base_schema import BaseSchema


class TenantSchema(BaseSchema):
    tenant_name: str
    domain: str
    subdomain: str
    logo_url: str | None = None
    oh_tenant_id: int
    entity_alias_name: str | None = None
    branch_alias_name: str | None = None
    product_unit_alias_name: str | None = None


class TenantRead(TenantSchema):
    created_at: datetime
    updated_at: datetime


class TenantCreate(TenantSchema):
    state: TenantState = TenantState.ACTIVE


class TenantUpdate(TenantSchema):
    id: int
    state: TenantState | None = None
    oh_tenant_id: int | None = None


class TenantEntityCreate(BaseSchema):
    legal_name: str
    short_name: str | None = None
    is_primary: bool = False


class TenantEntityUserCreate(BaseSchema):
    user_id: int
    tenant_entity_id: int
