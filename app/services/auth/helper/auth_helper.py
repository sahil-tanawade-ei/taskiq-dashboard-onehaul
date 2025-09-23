from app.constants.enums.tenant_enums import (
    TenantPreferenceType,
    TenantUserAuthSettingState,
    TenantUserAuthSettingTotpState,
)
from app.constants.enums.user_session_enums import MaxAllowedActiveSessions
from app.services.tenant.models.tenant_user import TenantUser


def totp_setup_required(tenant_user: TenantUser) -> bool:
    auth_settings = tenant_user.auth_settings

    tenant_preferences = tenant_user.tenant.tenant_preferences

    entity_totp_mandatory = any(
        pref.preference_type == TenantPreferenceType.TOTP_IMPLEMENTATION.value
        and pref.data.get("is_mandatory") is True
        for pref in tenant_preferences
    )

    if entity_totp_mandatory and not auth_settings:
        return True

    if auth_settings:
        user_totp_enabled = any(
            settings.state == TenantUserAuthSettingState.ACTIVE.value
            and settings.totp_state != TenantUserAuthSettingTotpState.COMPLETED.value
            for settings in auth_settings
        )
        if user_totp_enabled:
            return True

    return False


def totp_verification_required(tenant_user: TenantUser, is_totp_setup_required: bool) -> bool:
    tenant_preferences = tenant_user.tenant.tenant_preferences
    auth_settings = tenant_user.auth_settings

    entity_totp_mandatory = any(
        pref.preference_type == TenantPreferenceType.TOTP_IMPLEMENTATION.value
        and pref.data.get("is_mandatory") is True
        for pref in tenant_preferences
    )

    user_totp_enabled = None

    if auth_settings:
        user_totp_enabled = any(
            settings.state == TenantUserAuthSettingState.ACTIVE.value
            and settings.totp_state == TenantUserAuthSettingTotpState.COMPLETED.value
            for settings in auth_settings
        )

    if is_totp_setup_required or (entity_totp_mandatory and not auth_settings) or user_totp_enabled:
        return True

    return False

def max_session_limit_reached(active_session_counts) -> bool:
    return active_session_counts > MaxAllowedActiveSessions.DEFAULT_LIMIT.value
