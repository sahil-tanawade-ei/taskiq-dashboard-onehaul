from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_, func
from starlette.requests import Request
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.constants.enums.location_enums import ClusterViewMode
from app.services.commodities.models.tenant_commodity_groups import TenantCommodityGroups
from app.services.commodities.repositories.commodity_group_repository import (
    CommodityGroupRepository,
)
from app.services.commodities.schemas.get_commodity_group_details import (
    GetCommodityGroupDetailsRequest,
    GetCommodityGroupDetailsResponse,
)


class GetCommodityGroupDetails(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: GetCommodityGroupDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.commodity_group_repo = CommodityGroupRepository(db_session=db_session)

    async def execute(self) -> GetCommodityGroupDetailsResponse:
        commodity_group_id = self.request_dto.id
        
        commodity_group = await self.commodity_group_repo.find_by_id(commodity_group_id)

        if commodity_group is None:
            raise AppValidationError(
                f"Commodity Group with id {self.request_dto.id} does not exist."
            )
            
        return GetCommodityGroupDetailsResponse.model_validate(commodity_group)
