from typing import Any

from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_schema import BaseSchema


class GetTenantUserPermissionsRequest(BaseSchema):
    user_id: int
    platform_mode: PlatformModes
    tenant_entity_id: int | None = None


class GetTenantUserPermissionsResponse(BaseSchema):
    data: dict[str, Any]
