from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError, AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user_preference import TenantUserPreference
from app.services.tenant.schemas.tenant_user_preference import (
    TenantUserNavPreferenceReadSummary,
    TenantUserPreferenceUpdate,
)


class TenantUserPreferenceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantUserPreference)

    async def create_tenant_user_preferences(
            self, create_dto: TenantUserNavPreferenceReadSummary
    ) -> TenantUserNavPreferenceReadSummary:
        pass

        tenant_user_preferences = TenantUserPreference(create_dto)

        try:
            self.db_session.add(tenant_user_preferences)
            await self.db_session.flush()
            return tenant_user_preferences
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating tenant user preferences: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant creation: {e!s}") from e

    async def update_tenant_user_preferences(
            self, dto: TenantUserPreferenceUpdate
    ) -> TenantUserNavPreferenceReadSummary:
        tenant_user_id = dto.tenant_user_id
        preference_type = dto.preference_type
        applicability = dto.applicability
        tenant_user_preference = await self.find_or_initialized_by(
            {"tenant_user_id": tenant_user_id, "preference_type": preference_type, "applicability": applicability})

        if not tenant_user_preference:
            raise AppValidationError(f"tenant_user_preference with id {id} not found")

        try:
            for key, value in dto.to_dict().items():
                if value is not None and hasattr(tenant_user_preference, key):
                    setattr(tenant_user_preference, key, value)

            tenant_user_preference = await self.update_and_flush(tenant_user_preference)

            return TenantUserNavPreferenceReadSummary.model_validate(tenant_user_preference)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Error creating tenant_user_preference: {str(e)}")
