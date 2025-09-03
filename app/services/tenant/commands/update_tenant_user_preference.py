from sqlalchemy.ext.asyncio import AsyncSession
from app.extensions.base_command import BaseCommand
from app.services.tenant.repositories.tenant_user_preference_repo import TenantUserPreferenceRepository
from app.services.tenant.schemas.update_tenant_user_nav_preference import UpdateTenantUserNavigationPreferenceRequest, UpdateTenantUserNavigationPreferenceResponse
from app.services.tenant.schemas.tenant_user_preference import TenantUserPreferenceUpdate, TenantUserPreferenceRead

class UpdateTenantUserPreference(BaseCommand):
    def __init__(self, request_dto: UpdateTenantUserNavigationPreferenceRequest, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_preference_repo = TenantUserPreferenceRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantUserNavigationPreferenceResponse:
        preferences = self.request_dto.preferences

        responses = {

        }
        if preferences:
            for _mode, preference in preferences.items():
                dto = TenantUserPreferenceUpdate.model_validate(preference)

                tenant_entity = await self.tenant_user_preference_repo.update_tenant_user_preferences(dto=dto)

                if tenant_entity.preference_type:
                    responses[tenant_entity.preference_type] = TenantUserPreferenceRead.model_validate(tenant_entity)

        return UpdateTenantUserNavigationPreferenceResponse.model_validate({"message": "Preferences updated successfully."})

