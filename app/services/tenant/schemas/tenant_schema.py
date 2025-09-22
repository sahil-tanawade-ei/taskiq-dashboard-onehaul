from datetime import datetime

from app.constants.enums.tenant_enums import TenantAliasNames, TenantState
from app.extensions.base_schema import BaseSchema


class TenantSchema(BaseSchema):
    id: int
    tenant_name: str
    domain: str
    subdomain: str
    logo_url: str | None = None
    oh_tenant_id: int
    entity_alias_name: str | None = TenantAliasNames.ENTITY
    branch_alias_name: str | None = TenantAliasNames.BRANCH
    product_unit_alias_name: str | None = TenantAliasNames.PRODUCT_UNIT

class TenantRead(TenantSchema):
    created_at: datetime
    updated_at: datetime


class TenantCreate(TenantSchema):
    state: TenantState = TenantState.ACTIVE
    id: int | None = None


class TenantUpdate(BaseSchema):
    id: int
    tenant_name: str | None = None
    domain: str | None = None
    subdomain: str | None = None
    logo_url: str | None = None
    oh_tenant_id: int | None = None
    entity_alias_name: str | None = TenantAliasNames.ENTITY
    branch_alias_name: str | None = TenantAliasNames.BRANCH
    product_unit_alias_name: str | None = TenantAliasNames.PRODUCT_UNIT
    state: TenantState | None = None


class TenantEntityCreate(BaseSchema):
    legal_name: str
    short_name: str | None = None
    is_primary: bool = False


class TenantEntityUserCreate(BaseSchema):
    user_id: int
    tenant_entity_id: int


class OnboardTenantSchema(TenantSchema):
    id: int | None = None
    tenant_name: str
    domain: str
    subdomain: str
    logo_url: str | None = None
    oh_tenant_id: int | None = None
    entity_alias_name: str | None = TenantAliasNames.ENTITY
    branch_alias_name: str | None = TenantAliasNames.BRANCH
    product_unit_alias_name: str | None = TenantAliasNames.PRODUCT_UNIT
    state: TenantState = TenantState.ACTIVE

