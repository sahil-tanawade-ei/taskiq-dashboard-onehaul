from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_preference import TenantPreference
from app.services.tenant.schemas.tenant_preference_schema import (
    TenantPreferenceRead,
    TenantPreferenceUpsert,
)


class TenantPreferenceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantPreference)

    async def upsert_tenant_preference(
            self, upsert_dto: TenantPreferenceUpsert
    ) -> TenantPreferenceRead:
        tenant_id = upsert_dto.tenant_id

        tenant_preference = await self.find_or_initialized_by({"tenant_id": tenant_id, "preference_type": upsert_dto.preference_type})

        tenant_preference = await self.update(tenant_preference, **upsert_dto.to_dict())

        await self.db_session.flush()

        return TenantPreferenceRead.model_validate(tenant_preference)

