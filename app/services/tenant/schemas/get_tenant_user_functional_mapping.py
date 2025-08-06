from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityRead
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingRead,
)


class GetTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int


class TenantUserFunctionalMappingResponse(TenantUserFunctionalMappingRead):
    tenant_entity: TenantEntityRead


class GetTenantUserFunctionalMappingResponse(BaseSchema):
    data: list[TenantUserFunctionalMappingResponse] | None = None
