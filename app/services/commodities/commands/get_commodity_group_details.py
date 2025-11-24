from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_, func
from starlette.requests import Request
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.constants.enums.commodity_enums import TenantCommodityGroupsState
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.commodities.repositories.commodity_group_repository import (
    CommodityGroupRepository,
)
from app.services.commodities.repositories.tenant_commodity_repository import TenantCommodityRepository
from app.services.commodities.repositories.tenant_commodity_mapping_repository import TenantCommodityMappingRepository
from app.services.commodities.schemas.get_commodity_group_details import (
    GetCommodityGroupDetailsRequest,
    GetCommodityGroupDetailsResponse,
)
from utility_app.constants.enums.commodity_enums import CommodityLevelMappings


class GetCommodityGroupDetails(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: GetCommodityGroupDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.commodity_repo = TenantCommodityRepository(db_session=db_session)
        self.commodity_group_repo = CommodityGroupRepository(db_session=db_session)
        self.commodity_mapping_repo = TenantCommodityMappingRepository(db_session=db_session)

    async def execute(self) -> GetCommodityGroupDetailsResponse:
        commodity_group_id = self.request_dto.id
        tenant_commodity_id = self.request_dto.tenant_commodity_id
        if tenant_commodity_id:
            commodity_group = await self.commodity_group_repo.find_by("tenant_commodity_id", tenant_commodity_id)
        elif commodity_group_id:
            commodity_group = await self.commodity_group_repo.find_by_id(commodity_group_id)
        else:
            raise AppValidationError(message="Could not find commodity")
        base_join_condition = TenantCommodityMapping.child_tenant_commodity_id == TenantCommodity.id
        total_count_query = select(func.count()).select_from(TenantCommodityMapping,TenantCommodity).join(TenantCommodityMapping, base_join_condition).where(
            TenantCommodity.level == CommodityLevelMappings.SUB_HEADING.value,
            TenantCommodityMapping.tenant_commodity_group_id == commodity_group.id,
            TenantCommodityMapping.state == TenantCommodityGroupsState.ACTIVE.value,
            )
        
        total_count_response = await self.commodity_mapping_repo.execute_query(total_count_query)

        total_count = total_count_response[0]
        
        if commodity_group is None:
            raise AppValidationError(
                f"Commodity Group with id {self.request_dto.id} does not exist."
            )
        resp = GetCommodityGroupDetailsResponse.model_validate(commodity_group)
        resp.total_hs_codes = total_count
        return resp
