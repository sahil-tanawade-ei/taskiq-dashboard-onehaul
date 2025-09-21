from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingWithEntityRead,
)


class GetTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int


class TenantUserFunctionalMappingResponse(TenantUserFunctionalMappingWithEntityRead):
    pass


class GetTenantUserFunctionalMappingResponse(BaseSchema):
    data: list[TenantUserFunctionalMappingResponse] = []
