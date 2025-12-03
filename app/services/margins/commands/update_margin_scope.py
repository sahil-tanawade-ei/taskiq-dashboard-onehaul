from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.margin import MarginRead
from app.services.margins.schemas.update_margin_scope import UpdateMarginScopeRequest, UpdateMarginScopeResponse


class UpdateMarginScope(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateMarginScopeRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session)

    async def execute(self) -> MarginRead:
        # Find margin by ID
        margin = await self.margin_repo.find_by_id(self.request_dto.id)
        
        if not margin:
            raise AppDatabaseError(
                message="Margin not found",
                details={"id": self.request_dto.id}
            )
        
        # Update only rate_type and rate_owning_entity_ids if provided
        if self.request_dto.rate_type is not None:
            margin.rate_type = self.request_dto.rate_type
        
        if self.request_dto.rate_owning_entity_ids is not None:
            margin.rate_owning_entity_ids = self.request_dto.rate_owning_entity_ids
        
        # Save changes
        await self.margin_repo.update_and_flush(margin)
        
        # Return updated margin
        return MarginRead.model_validate(margin)

