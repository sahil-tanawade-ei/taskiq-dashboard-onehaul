from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityCreate
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    OnboardTenantProductSeatMapping,
)
from app.services.tenant.schemas.tenant_product_units_schema import OnboardTenantProductUnits


class CreateTenantEntityRequest(TenantEntityCreate):
    product_seats: list[OnboardTenantProductSeatMapping] | None = None
    product_units: list[OnboardTenantProductUnits] | None = None

class CreateTenantEntityResponse(BaseSchema):
    id: int
    legal_name: str
    short_name: str