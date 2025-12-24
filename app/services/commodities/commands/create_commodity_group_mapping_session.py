from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.commodity_group_session_repository import (
    CommodityGroupSessionRepository,
)
from app.services.commodities.schemas.commodity_group_session import CommodityGroupSessionCreate
from app.services.commodities.schemas.create_commodity_group_session import (
    CreateCommodityGroupSessionRequest,
    CreateCommodityGroupSessionResponse,
)


class CreateCommodityGroupSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateCommodityGroupSessionRequest):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.commodity_session_repo = CommodityGroupSessionRepository(db_session)

    async def execute(self) -> CreateCommodityGroupSessionResponse:
        create_dto = CommodityGroupSessionCreate.model_validate(self.request_dto)

        created_commodity_group_session = await self.commodity_session_repo.create(create_dto)

        return CreateCommodityGroupSessionResponse.model_validate(created_commodity_group_session)
