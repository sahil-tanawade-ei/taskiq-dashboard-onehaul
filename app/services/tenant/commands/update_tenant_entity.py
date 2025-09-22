from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.core.error_handler import AppDatabaseError
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.schemas.update_tenant_entity_schema import (
    UpdateTenantEntityRequest,
    UpdateTenantEntityResponse,
)

class UpdateTenantEntity(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantEntityRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantEntityResponse:
        try:
            updated_entity = await self.tenant_entity_repo.update(self.request_dto)
            await self.db_session.commit()
            return UpdateTenantEntityResponse.model_validate(updated_entity)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to update tenant entity: {e}") from e

