from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_preference_repository import TenantPreferenceRepository
from app.services.tenant.schemas.get_tenant_preference_details import GetTenantPreferenceDetailsRequest, GetTenantPreferenceDetailsResponse

class GetTenantPreferenceDetails(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantPreferenceDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_preference_repo = TenantPreferenceRepository(db_session=db_session)

    async def execute(self) -> GetTenantPreferenceDetailsResponse:
        breakpoint()
