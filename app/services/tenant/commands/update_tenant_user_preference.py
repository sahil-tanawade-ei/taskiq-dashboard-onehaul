from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_preference_repo import (
    TenantUserPreferenceRepository,
)
from app.services.tenant.schemas.tenant_user_preference import TenantUserPreferenceUpdate
from app.services.tenant.schemas.update_tenant_user_nav_preference_schema import (
    UpdateTenantUserNavigationPreferenceRequest,
    UpdateTenantUserNavigationPreferenceResponse,
)
from app.services.users.repositories.user_session_repository import UserSessionRepository



class UpdateTenantUserPreference(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantUserNavigationPreferenceRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.tenant_user_preference_repo = TenantUserPreferenceRepository(db_session=db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantUserNavigationPreferenceResponse:
        preferences = self.request_dto.preferences

        if preferences:
            for _mode, preference in preferences.items():
                dto = TenantUserPreferenceUpdate.model_validate(preference)

                await self.tenant_user_preference_repo.update_tenant_user_preferences(dto=dto)

        if self.request_dto.invalidate_user_session_cache:
            await self.user_session_repo.invalidate_user_session_cache_with_ids(user_id= self.request_dto.user_id, session_id= self.request_dto.session_id)

        return UpdateTenantUserNavigationPreferenceResponse.model_validate(
            {"message": "Preferences updated successfully."})

