from typing import Any

from pydantic import EmailStr

from app.constants.enums.tenant_enums import (
    TenantUserLoginMethods,
    TenantUserPlatformModes,
    TenantUserState,
)
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto


class DirectFilterFields(BaseSchema):
    is_blocked: bool | None = None
    onboarding_state: str | list[str] | None = None
    employment_entity_id: int | list[int] | None = None
    reporting_manager_id: int | list[int] | None = None
    is_exclusive: bool | None = None
    state: TenantUserState | list[TenantUserState] | None = None


class IndirectFilterFields(BaseSchema):
    email: EmailStr | None = None
    allowed_login_methods: list[TenantUserLoginMethods] | None = None
    allowed_platform_modes: list[TenantUserPlatformModes] | None = None
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantUsersRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantUsersResponseDto(BaseListResponseDto):
    pass
