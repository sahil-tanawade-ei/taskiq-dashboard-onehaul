from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_schema import TenantRead


class ReviewBulkSeaFclFreightRatesRequest(BaseSchema):
    rate_detail_id: int
    csv_url: str
    rate_detail_session_id: int | None = None
    current_tenant: TenantRead | None = None

class ReviewBulkSeaFclFreightRatesResponse(BaseSchema):
    rate_detail_id: int
