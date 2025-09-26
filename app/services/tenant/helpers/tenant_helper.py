from typing import Any


class TenantHelper:
    @staticmethod
    def serialize_tenant_users(tenant_users) -> list[dict[str, Any]]:
        return [
            {
                "id": tu.id,
                "tenant_id": tu.tenant_id,
                "user_id": tu.user_id,
                "name": tu.user.name,
                "email": tu.user.email,
                "primary_mobile_number": tu.user.primary_mobile_number,
                "primary_mobile_country_code": tu.user.primary_mobile_country_code,
                "employment_entity": {
                    "id": tu.employment_entity.id,
                    "legal_name": tu.employment_entity.legal_name,
                    "short_name": tu.employment_entity.short_name,
                },
                "reporting_manager": {
                    "id": tu.reporting_manager.id,
                    "name": tu.reporting_manager.name,
                    "email": tu.reporting_manager.email
                } if tu.reporting_manager else {},
                "is_blocked": tu.is_blocked,
                "allowed_platform_modes": tu.allowed_platform_modes,
                "state": tu.state,
                "onboarding_state": tu.onboarding_state,
                "allowed_login_methods": tu.allowed_login_methods,
                "is_exclusive": tu.is_exclusive,
                "exclusive_entity": {
                    "id": tu.exclusive_entity.id,
                    "legal_name": tu.exclusive_entity.legal_name,
                    "short_name": tu.exclusive_entity.short_name
                } if tu.exclusive_entity else {},
                "created_at": tu.created_at.isoformat(),
                "updated_at": tu.updated_at.isoformat(),
            }
            for tu in tenant_users
        ]

    @staticmethod
    def serialize_tenant_user(tenant_user) -> dict[str, Any]:
        user = tenant_user.user
        employment_entity = tenant_user.employment_entity
        reporting_manager = tenant_user.reporting_manager
        exclusive_entity = tenant_user.exclusive_entity

        return {
            "id": tenant_user.id,
            "state": tenant_user.state,
            "user_details": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "primary_mobile_number": user.primary_mobile_number,
                "primary_mobile_country_code": user.primary_mobile_country_code,
                "alternate_mobile_number": user.alternate_mobile_number,
                "alternate_mobile_country_code": user.alternate_mobile_country_code,
                "profile_image_url": user.profile_image_url
            },
            "employment_details": {
                "employment_entity": {
                    "id": employment_entity.id,
                    "legal_name": employment_entity.legal_name,
                    "short_name": employment_entity.short_name
                },
                "is_exclusive": tenant_user.is_exclusive,
                "exclusive_entity": {
                    "id": exclusive_entity.id,
                    "legal_name": exclusive_entity.legal_name,
                    "short_name": exclusive_entity.short_name
                } if exclusive_entity else {},
                "reporting_manager": {
                    "id": reporting_manager.id,
                    "name": reporting_manager.name,
                    "email": reporting_manager.email
                } if reporting_manager else {},
                "login_details": [
                    {
                        "method_name": method
                    } for method in tenant_user.allowed_login_methods
                ],
                "allowed_login_methods": tenant_user.allowed_login_methods,
                "platform_modes": tenant_user.allowed_platform_modes,
                "onboarding_state": tenant_user.onboarding_state,
                "created_at": tenant_user.created_at.isoformat(),
                "updated_at": tenant_user.updated_at.isoformat()
            }
        }

    @staticmethod
    def serialize_totp_user_settings(preference, mandatory_totp_tenant_user_ids, excluded_totp_tenant_user_ids):
        tenant_totp_non_mandatory = False

        if not preference.data.get('is_mandatory') and len(excluded_totp_tenant_user_ids) == 0:
            tenant_totp_non_mandatory = True

        tenant_totp_for_selected_users = False

        if not preference.data.get('is_mandatory') and len(mandatory_totp_tenant_user_ids) > 0:
            tenant_totp_for_selected_users = True

        tenant_totp_mandatory = False

        if preference.data.get('is_mandatory') and excluded_totp_tenant_user_ids == 0:
            tenant_totp_mandatory = True

        return {"tenant_totp_non_mandatory": tenant_totp_non_mandatory,
                "tenant_totp_for_selected_users": tenant_totp_for_selected_users,
                "tenant_totp_mandatory": tenant_totp_mandatory}
