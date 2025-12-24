from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.commodity_group_session_repository import (
    CommodityGroupSessionRepository,
)
from app.services.commodities.schemas.get_current_commodity_group_session import (
    GetCurrentCommodityGroupSessionRequest,
    GetCurrentCommodityGroupSessionResponse,
)


class GetCurrentCommodityGroupSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetCurrentCommodityGroupSessionRequest):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.commodity_group_session_repo = CommodityGroupSessionRepository(db_session=db_session)

    async def execute(self) -> GetCurrentCommodityGroupSessionResponse:
        commodity_group_session = await self.commodity_group_session_repo.get_current_by_group_id(
            commodity_group_id=self.request_dto.commodity_group_id
        )
        response = GetCurrentCommodityGroupSessionResponse.model_validate(commodity_group_session)
        return response
