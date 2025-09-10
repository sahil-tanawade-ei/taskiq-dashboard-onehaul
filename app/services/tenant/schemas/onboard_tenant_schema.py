from app.constants.enums.tenant_enums import TenantState
from app.services.product_seat.schema.tenant_product_seat_schema import TenantProductSeatCreate
from app.services.tenant.schemas.tenant_entity import TenantEntityOnboard
from app.services.tenant.schemas.tenant_schema import TenantSchema, TenantRead


class OnboardTenantRequest(TenantSchema):
    tenant_name: str
    domain: str
    subdomain: str
    state: TenantState = TenantState.ACTIVE
    tenant_entity: TenantEntityOnboard
    product_seats: list[TenantProductSeatCreate] | None = []

class OnboardTenantResponse(TenantRead):
    message: str | None = None