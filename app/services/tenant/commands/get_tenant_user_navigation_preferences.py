from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.constants.enums.tenant_user_preference_enums import TenantUserPreferenceTypeValue, \
    TenantUserPreferenceAdminMode, TenantUserLogisticsMode, TenantUserAnalyticsMode
from app.extensions.base_command import BaseCommand
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_user_preference import TenantUserPreference
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.get_tenant_user_nav_preference import GetTenantUserNavPreferenceRequest, \
    GetTenantUserNavPreferenceResponse
from app.services.tenant.schemas.tenant_user_preference import TenantUserPreferenceRead
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import \
    TenantUserFunctionalMappingRepository


class GetTenantUserNavPreference(BaseCommand):
    def __init__(self, request_dto: GetTenantUserNavPreferenceRequest, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session

    async def execute(self) -> GetTenantUserNavPreferenceResponse:
        query = Select(TenantUserPreference).where(
            TenantUserPreference.applicability == "navigation",
            TenantUserPreference.tenant_user_id == self.request_dto.tenant_user_id
        )

        include_entity = self.request_dto.include_entity

        if include_entity:
            query = query.options(joinedload(TenantUserPreference.tenant_entity))

        results = (await self.db_session.execute(query)).scalars().all()

        results = [
            {
                **result.to_dict(),
                **({"tenant_entity": result.tenant_entity.to_dict() if result.tenant_entity else None}
                   if include_entity else {})
            }
            for result in results
        ]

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
                admin_center = await self.get_admin_center_mode_default_config()
                responses['admin_center'] = admin_center

            if key == 'analytics' and key not in responses:
                responses['analytics'] = await self.get_analytics_mode_default_config()

            if key == 'logistics':
                if key not in responses or not responses['logistics'].tenant_entity_id:
                    responses['logistics'] = await self.get_logistics_mode_default_config(
                        logistics=responses.get('logistics', TenantUserPreferenceRead()))

        return GetTenantUserNavPreferenceResponse.model_validate({"preferences": responses})

    async def get_navigation_mode_default_config(self) -> TenantUserPreferenceRead:
        tenant_user_repo = TenantUserRepository(self.db_session)
        tenant_user = await tenant_user_repo.find_by_id(self.request_dto.tenant_user_id)
        allowed_modes = tenant_user.allowed_platform_modes

        config = {"preference_type": TenantUserPreferenceTypeValue.Navigation_Mode.value}

        if 'logistics' in allowed_modes:
            config["default_value"] = TenantUserPreferenceTypeValue.LOGISTICS.value
        else:
            config["default_value"] = allowed_modes[0]

        return TenantUserPreferenceRead.model_validate(config)

    async def get_admin_center_mode_default_config(self) -> TenantUserPreferenceRead:
        config = {"preference_type": TenantUserPreferenceTypeValue.ADMIN_CENTER.value,
                  "default_value": TenantUserPreferenceAdminMode.GENERAL.value}

        return TenantUserPreferenceRead.model_validate(config)

    async def get_logistics_mode_default_config(self, logistics) -> TenantUserPreferenceRead:
        entity_mapping = None

        if not logistics.tenant_entity_id and self.request_dto.include_entity:
            functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=self.db_session)
            entity_mapping = await functional_mapping_repo.fetch_oldest_active_entity(
                tenant_user_id=self.request_dto.tenant_user_id)


        config = {"preference_type": TenantUserPreferenceTypeValue.LOGISTICS.value,
                  "default_value": TenantUserLogisticsMode.RMS.value}

        if entity_mapping:
            config["tenant_entity_id"] = entity_mapping.tenant_entity_id
            config["tenant_entity"] = entity_mapping.tenant_entity

        return TenantUserPreferenceRead.model_validate(config)

    async def get_analytics_mode_default_config(self) -> TenantUserPreferenceRead:
        config = {"preference_type": TenantUserPreferenceTypeValue.ANALYTICS.value,
                  "default_value": TenantUserAnalyticsMode.GENERAL.value}
        return TenantUserPreferenceRead.model_validate(config)
