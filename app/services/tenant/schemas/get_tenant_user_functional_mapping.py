from app.extensions.base_schema import BaseSchema
from app.services.product_seat.schema.tenant_product_seat_schema import TenantProductSeatReadSummary
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchReadSummary
from app.services.tenant.schemas.tenant_user_functional_mapping import TenantUserFunctionalMappingWithEntityRead


class GetTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int
    include_branches: bool = False
    include_product_seats: bool = False


class TenantUserFunctionalMappingResponse(TenantUserFunctionalMappingWithEntityRead):
    pass


class GetTenantUserFunctionalMappingResponse(BaseSchema):
    data: list[TenantUserFunctionalMappingResponse] = []
