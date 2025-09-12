from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityCreate
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import OnboardTenantProductSeatMapping


class CreateTenantEntityRequest(TenantEntityCreate):
    product_seats: list[OnboardTenantProductSeatMapping] | None = None

class CreateTenantEntityResponse(BaseSchema):
    id: int
    legal_name: str
    short_name: str