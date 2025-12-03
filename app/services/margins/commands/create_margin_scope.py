from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.margin import MarginCreate, MarginRead


class CreateMarginScope(AsyncBaseCommand):
    def __init__(self, request_dto: MarginCreate, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session)

    async def execute(self) -> MarginRead:
        margin_create_dto = MarginCreate.model_validate(self.request_dto)
        created_margin = await self.margin_repo.create_margin(margin_create_dto)

        return MarginRead.model_validate(created_margin)

