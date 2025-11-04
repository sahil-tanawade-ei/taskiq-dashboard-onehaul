from app.services.tenant.schemas.tenant_entity import TenantEntityRead, TenantEntityUpdate
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    OnboardTenantProductSeatMapping,
)


class UpdateTenantEntityRequest(TenantEntityUpdate):
    product_seats: list[OnboardTenantProductSeatMapping] | None = None


class UpdateTenantEntityResponse(TenantEntityRead):
    pass

