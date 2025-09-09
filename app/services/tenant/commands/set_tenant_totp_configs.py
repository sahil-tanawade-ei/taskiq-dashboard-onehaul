from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_preference_repository import TenantPreferenceRepository
from app.services.tenant.schemas.set_tenant_totp_configs_schema import (
    SetTenantTotpConfigsRequest,
    SetTenantTotpConfigsResponse,
)
from app.services.tenant.schemas.tenant_preference_schema import TenantPreferenceUpsert


class SetTenantTotpConfigs(AsyncBaseCommand):
    def __init__(self, request_dto: SetTenantTotpConfigsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_preference_repo = TenantPreferenceRepository(db_session=db_session)

    async def execute(self) -> SetTenantTotpConfigsResponse:
        tenant_preference = self.request_dto.tenant_preference

        if tenant_preference:
            tenant_preference_dto = TenantPreferenceUpsert.model_validate(tenant_preference)
            await self.tenant_preference_repo.upsert_tenant_preference(upsert_dto=tenant_preference_dto)


        return SetTenantTotpConfigsResponse()
