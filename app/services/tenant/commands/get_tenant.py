from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant import Tenant
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.schemas.tenant_schema import TenantUpdate
from app.services.tenant.schemas.get_tenant import GetTenantResponse, GetTenantRequest


class GetTenant(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_repo = TenantRepository(db_session=db_session)

    async def execute(self) -> GetTenantResponse:
            query = (Select(Tenant).where(Tenant.id == self.request_dto.id))

            result = await self.db_session.execute(query)

            tenant = result.scalars().first()

            if not tenant:
                raise Exception(f"Tenant with id {self.request_dto.id} not found")

            return GetTenantResponse.model_validate(tenant)