
from app.extensions.base_schema import BaseSchema


class TenantCreate(BaseSchema):
    tenant_name: str
    primary_entity: str
    domain: str = "onehaul.io"
    subdomain: str
    logo_url: str | None = None

