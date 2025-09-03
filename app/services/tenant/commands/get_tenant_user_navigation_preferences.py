from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession
from app.extensions.base_command import BaseCommand
from app.services.tenant.models.tenant_user_preference import TenantUserPreference
from app.services.tenant.schemas.get_tenant_user_nav_preference import GetTenantUserNavPreferenceRequest, GetTenantUserNavPreferenceResponse
from app.services.tenant.schemas.tenant_user_preference import TenantUserPreferenceRead


class GetTenantUserNavPreference(BaseCommand):
    def __init__(self, request_dto: GetTenantUserNavPreferenceRequest, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session

    async def execute(self) -> GetTenantUserNavPreferenceResponse:

        query = Select(TenantUserPreference).where(
            TenantUserPreference.applicability == "navigation",
        )

        results = (await self.db_session.execute(query)).scalars().all()
        results  = [result.to_dict() for result in results]
        responses = {}
        if results:
            for result in results:
                if result['preference_type']:

                    responses[result['preference_type']] = TenantUserPreferenceRead.model_validate(result)

        return GetTenantUserNavPreferenceResponse.model_validate({ "preferences": responses})

