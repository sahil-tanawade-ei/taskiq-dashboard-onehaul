from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityCreate


class CreateTenantCommodityRequest(TenantCommodityCreate):
    pass


class CreateTenantCommodityResponse(BaseSchema):
    id: int
