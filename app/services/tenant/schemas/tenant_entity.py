from app.extensions.base_schema import BaseSchema


class TenantEntityRead(BaseSchema):
    id: int
    tenant_id: int
    legal_name: str
    short_name: str
    is_primary: bool


class TenantEntityReadSummary(BaseSchema):
    id: int
    legal_name: str
    short_name: str
