from sqlalchemy.ext.asyncio import AsyncSession
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.commodity_group_repository import CommodityGroupRepository   
from app.services.commodities.schemas.deactivate_commodity_group import (
    DeactivateCommodityGroupRequest,
    DeactivateCommodityGroupResponse,
)
from app.core.error_handler import AppValidationError


class DeactivateCommoodityGroup(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateCommodityGroupRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.commodity_group_repo = CommodityGroupRepository(db_session=db_session)

    async def execute(self) -> DeactivateCommodityGroupResponse:
        commodity_group_id = self.request_dto.commodity_group_id

        commodity_group = await self.commodity_group_repo.find_by_id(commodity_group_id)
        if not commodity_group:
            raise AppValidationError("Group not found.")

        deleted_commodity_group = await self.commodity_group_repo.mark_as_inactive(commodity_group)
        breakpoint()
        return DeactivateCommodityGroupResponse.model_validate({"commodity_group_id": deleted_commodity_group.id})
