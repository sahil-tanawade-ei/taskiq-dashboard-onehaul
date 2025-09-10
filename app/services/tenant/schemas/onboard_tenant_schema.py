from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityOnboard
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import OnboardTenantProductSeatMapping
from app.services.tenant.schemas.tenant_schema import TenantRead, OnboardTenantSchema


class OnboardTenantRequest(BaseSchema):
    tenant: OnboardTenantSchema
    tenant_entity: TenantEntityOnboard
    product_seats: list[OnboardTenantProductSeatMapping] | None = None


class OnboardTenantResponse(TenantRead):
    message: str | None = None
