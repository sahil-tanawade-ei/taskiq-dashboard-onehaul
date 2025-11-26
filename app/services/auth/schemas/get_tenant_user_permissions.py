from typing import Any

from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_schema import BaseSchema


class GetTenantUserPermissionsRequest(BaseSchema):
    tenant_user_id: int
    platform_mode: PlatformModes


class GetTenantUserPermissionsResponse(BaseSchema):
    data: dict[str, Any]
