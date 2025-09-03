from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_user_preference_enums import TenantUserPreferenceTypeValue
from app.extensions.base_command import BaseCommand
from app.services.tenant.models.tenant_user_preference import TenantUserPreference
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.get_tenant_user_nav_preference import GetTenantUserNavPreferenceRequest, \
    GetTenantUserNavPreferenceResponse
from app.services.tenant.schemas.tenant_user_preference import TenantUserPreferenceRead


class GetTenantUserNavPreference(BaseCommand):
    def __init__(self, request_dto: GetTenantUserNavPreferenceRequest, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session

    async def execute(self) -> GetTenantUserNavPreferenceResponse:
        query = Select(TenantUserPreference).where(
            TenantUserPreference.applicability == "navigation",
        ).where(TenantUserPreference.tenant_user_id == self.request_dto.tenant_user_id)

        results = (await self.db_session.execute(query)).scalars().all()
        results = [result.to_dict() for result in results]
        responses = {}
        if results:
            for result in results:
                if result['preference_type']:
                    responses[result['preference_type']] = TenantUserPreferenceRead.model_validate(result)

        preference_types = TenantUserPreferenceTypeValue

        for preference_type in preference_types:

            key = preference_type.value

            if key == 'navigation_mode' and key not in responses:
                navigation_mode = await self.get_navigation_mode_default_config()
                responses['navigation_mode'] = navigation_mode

            if key == 'admin_center' and key not in responses:
                responses['admin_center'] = await self.get_admin_center_mode_default_config()

            if key == 'analytics' and key not in responses:
                responses['analytics'] = await self.get_analytics_mode_default_config()
            breakpoint()
            if key == 'logistics' and key not in responses:
                responses['logistics'] = await self.get_logistics_mode_default_config()

        return GetTenantUserNavPreferenceResponse.model_validate({"preferences": responses})

    async def get_navigation_mode_default_config(self) -> GetTenantUserNavPreferenceResponse:
        tenant_user_repo = TenantUserRepository(self.db_session)
        tenant_user = await tenant_user_repo.find_by_id(self.request_dto.tenant_user_id)
        allowed_modes = tenant_user.allowed_platform_modes
        config = {"default_value": "general"}

        if 'logistics' in allowed_modes:
            config[:"preference_type"] = 'logistics'
        else:
            config[:"preference_type"] = allowed_modes[0]

        return GetTenantUserNavPreferenceResponse.model_validate(config)

    async def get_admin_center_mode_default_config(self):
        config = {"preference_type": "admin_center", "default_value": "general"}
        return GetTenantUserNavPreferenceResponse.model_validate(config)

    async def get_logistics_mode_default_config(self):
        config = {"preference_type": "logistics", "default_value": "rms"}
        return GetTenantUserNavPreferenceResponse.model_validate(config)

    async def get_analytics_mode_default_config(self):
        config = {"preference_type": "analytics", "default_value": "general"}
        return GetTenantUserNavPreferenceResponse.model_validate(config)