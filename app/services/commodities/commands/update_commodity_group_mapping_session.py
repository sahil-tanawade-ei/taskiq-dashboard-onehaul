from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.commodity_group_session_repository import (
    CommodityGroupSessionRepository,
)
from app.services.commodities.schemas.update_commodity_group_session import (
    UpdateCommodityGroupSessionRequest,
    UpdateCommodityGroupSessionResponse,
)


class UpdateCommodityGroupSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateCommodityGroupSessionRequest):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.commodity_group_session_repo = CommodityGroupSessionRepository(db_session=db_session)

    async def execute(self) -> UpdateCommodityGroupSessionResponse:
        commodity_group_session = await self.commodity_group_session_repo.find_by_id(
            self.request_dto.id
        )

        updated_data = await self.commodity_group_session_repo.update_commodity_group_session(
            commodity_group_session=commodity_group_session,
            update_dto=self.request_dto,
        )

        return UpdateCommodityGroupSessionResponse.model_validate(updated_data)
