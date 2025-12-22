from pydantic import BaseModel


class CheckTenantUserFunctionalMappingRequest(BaseModel):
    tenant_user_id: int
    tenant_entity_id: int
    tenant_entity_branch_id: int | None = None
    tenant_product_unit_id: int | None = None


class CheckTenantUserFunctionalMappingResponse(BaseModel):
    mapping_exist: bool
