from app.constants.enums.tenant_enums import TenantEntityUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityRead


class GetTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int


class TenantUserFunctionalMappingResponse(BaseSchema):
    id: int
    tenant_user_id: int
    tenant_entity_id: int
    tenant_entity: TenantEntityRead
    platform_mode: str
    state: str | TenantEntityUserFunctionalMappingState


class GetTenantUserFunctionalMappingResponse(BaseSchema):
    mappings: list[TenantUserFunctionalMappingResponse] | None = None
