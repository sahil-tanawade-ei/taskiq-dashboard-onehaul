from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_schema import BaseSchema


class GetRolesPermissionKeysRequest(BaseSchema):
    role_ids: list[int]
    platform_mode: PlatformModes
    product_seat_ids: list[int] | None = None


class GetRolesPermissionKeysResponse(BaseSchema):
    permission_keys: list[str]
