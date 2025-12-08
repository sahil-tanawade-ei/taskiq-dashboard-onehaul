from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityReadSummary


class GetTenantUserRolesRequest(BaseSchema):
    tenant_user_id: int
    platform_mode: PlatformModes = PlatformModes.ADMIN_CENTER


class ResponseRole(BaseSchema):
    id: int
    display_name: str
    functions: list[str]


class ResponseTenantUserRole(BaseSchema):
    role_detail: ResponseRole
    entities: list[TenantEntityReadSummary] | None = None


class GetTenantUserRolesResponse(BaseSchema):
    data: list[ResponseTenantUserRole]
