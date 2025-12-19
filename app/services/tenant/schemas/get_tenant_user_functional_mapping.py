from typing import Any

from app.constants.enums.oh_admin_enums import ResourceFunction, ResourceRoleDataScope
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingWithEntityRead,
)
from app.services.users.schemas.user_schema import UserReadSummary


class GetTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int


class ResponseTenantUserRoles(BaseSchema):
    role_details: list[dict[str, Any]] = []
    reporting_manager: UserReadSummary
    role_functions: list[ResourceFunction]
    data_scope: ResourceRoleDataScope


class TenantUserFunctionalMappingResponse(TenantUserFunctionalMappingWithEntityRead):
    tenant_user_roles: list[ResponseTenantUserRoles] = []


class GetTenantUserFunctionalMappingResponse(BaseSchema):
    data: list[TenantUserFunctionalMappingResponse] = []
