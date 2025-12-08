from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models.margin import Margin
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.update_margin_scope import UpdateMarginScopeRequest, UpdateMarginScopeResponse


class UpdateMarginScope(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateMarginScopeRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session)

    async def execute(self) -> UpdateMarginScopeResponse:
        query = select(Margin).where(Margin.id == self.request_dto.id)
        result = await self.db_session.execute(query)
        margin = result.scalar_one_or_none()
        
        if not margin:
            raise AppDatabaseError(
                message="Margin not found",
                details={"id": self.request_dto.id}
            )
        
        if self.request_dto.rate_type is not None:
            margin.rate_type = self.request_dto.rate_type
        
        if self.request_dto.rate_owning_tenant_entity_ids is not None:
            margin.rate_owning_tenant_entity_ids = self.request_dto.rate_owning_tenant_entity_ids

        updated_margin = await self.margin_repo.update_and_flush(margin)

        return UpdateMarginScopeResponse(id=updated_margin.id, message="Margin scope updated successfully")

