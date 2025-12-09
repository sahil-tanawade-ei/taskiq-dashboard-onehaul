from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingWithEntityRead,
)
from app.services.users.schemas.user_schema import UserReadSummary


class GetTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int


class ResponseTenantUserRole(BaseSchema):
    role_detail: dict = {}
    reporting_manager: UserReadSummary


class TenantUserFunctionalMappingResponse(TenantUserFunctionalMappingWithEntityRead):
    tenant_user_roles: list[ResponseTenantUserRole] = []


class GetTenantUserFunctionalMappingResponse(BaseSchema):
    data: list[TenantUserFunctionalMappingResponse] = []
