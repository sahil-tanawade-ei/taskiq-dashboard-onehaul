from app.extensions.base_schema import BaseSchema


class BaseTenantEntity(BaseSchema):
    tenant_id: int
    legal_name: str
    short_name: str
    is_primary: bool = False
    country_of_registration: str | None = None


class TenantEntityCreate(BaseTenantEntity):
    pass


class TenantEntityRead(BaseTenantEntity):
    id: int


class TenantEntityReadSummary(BaseSchema):
    id: int
    legal_name: str
    short_name: str
