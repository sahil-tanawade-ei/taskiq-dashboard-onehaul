from typing import List, Dict, Any


class TenantHelper:
    @staticmethod
    def serialize_tenant_users(tenant_users) -> List[Dict[str, Any]]:
        return [
            {
                "id": tu.id,
                "tenant_id": tu.tenant_id,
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
                "created_at": tu.created_at.isoformat(),
                "updated_at": tu.updated_at.isoformat(),
            }
            for tu in tenant_users
        ]
