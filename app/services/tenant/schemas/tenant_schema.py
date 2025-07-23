from app.extensions.base_schema import BaseSchema


class TenantCreate(BaseSchema):
    tenant_name: str
    domain: str
    subdomain: str
    logo_url: str | None = None
    oh_tenant_id: int


class TenantEntityCreate(BaseSchema):
    legal_name: str
    short_name: str | None = None
    is_primary: bool = False


class TenantEntityUserCreate(BaseSchema):
    user_id: int
    tenant_entity_id: int


class TenantRead(BaseSchema):
    id: int
    tenant_name: str
    domain: str
    subdomain: str
    logo_url: str | None = None
    oh_tenant_id: int
