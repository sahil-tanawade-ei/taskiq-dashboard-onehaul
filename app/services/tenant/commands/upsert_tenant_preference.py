from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_preference_repository import TenantPreferenceRepository
from app.services.tenant.schemas.tenant_preference_schema import TenantPreferenceUpsert
from app.services.tenant.schemas.upsert_tenant_preference_schema import (
    UpsertTenantPreferenceRequest,
    UpsertTenantPreferenceResponse,
)


class UpsertTenantPreference(AsyncBaseCommand):
    def __init__(self, request_dto: UpsertTenantPreferenceRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_preference_repo = TenantPreferenceRepository(db_session=db_session)

    async def execute(self) -> UpsertTenantPreferenceResponse:
        dto = TenantPreferenceUpsert.model_validate(self.request_dto)

        response = await self.tenant_preference_repo.upsert_tenant_preference(upsert_dto=dto)

        return UpsertTenantPreferenceResponse.model_validate(response)