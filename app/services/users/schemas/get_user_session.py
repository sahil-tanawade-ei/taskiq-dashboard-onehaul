from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_schema import BaseSchema


class GetUserSessionRequest(BaseSchema):
    session_id: int
    platform_mode: PlatformModes
    tenant_entity_id: int | None = None
