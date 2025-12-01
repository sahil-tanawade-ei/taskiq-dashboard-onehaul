from datetime import datetime

from pydantic import UUID4, BaseModel, EmailStr

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantUserLoginMethods
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_schema import TenantRead
from app.services.tenant.schemas.tenant_user_preference import TenantUserPreferenceRead


class GetUserSessionRequest(BaseSchema):
    session_id: int
    platform_mode: PlatformModes | None = None
    tenant_entity_id: int | None = None
    user_id: int | None = None


class UserSessionResponse(BaseSchema):
    id: int
    user_id: int
    expires_at: datetime
    state: str


class TenantUserResponse(BaseSchema):
    id: int
    tenant_id: int
    user_id: int
    allowed_platform_modes: list[PlatformModes] | None = None
    allowed_login_methods: list[TenantUserLoginMethods] | None = None


class UserResponse(BaseSchema):
    id: int
    name: str
    email: EmailStr
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    reference_id: UUID4
    profile_image_url: str | None = None


class TenantEntityResponse(BaseSchema):
    id: int
    legal_name: str
    short_name: str
    is_default: bool = False


class GetUserSessionResponse(BaseModel):
    session: UserSessionResponse
    tenant_user: TenantUserResponse
    user: UserResponse
    tenant_entities: list[TenantEntityResponse]
    tenant: TenantRead
    navigation_preferences: dict[str, TenantUserPreferenceRead] | None = None
    active_session_counts: int | None = None
    is_max_session_limit_reached: bool | None = None
    permissions: dict
    current_platform_mode: PlatformModes | None = None