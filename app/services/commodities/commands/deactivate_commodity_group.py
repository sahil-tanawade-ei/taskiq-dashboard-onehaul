from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.commodities.commands.delete_typesense_commodity import (
    DeleteTypesenseCommodityCommand,
)

from app.core.error_handler import AppValidationError
from app.core.request_context import get_context_headers
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.commodity_group_repository import (
    CommodityGroupRepository,
)
from app.services.commodities.schemas.deactivate_commodity_group import (
    DeactivateCommodityGroupRequest,
    DeactivateCommodityGroupResponse,
)


class DeactivateCommoodityGroup(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateCommodityGroupRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.commodity_group_repo = CommodityGroupRepository(db_session=db_session)

    async def execute(self) -> DeactivateCommodityGroupResponse:
        context_headers = get_context_headers()
        commodity_group_id = self.request_dto.commodity_group_id
        oh_tenant_id= context_headers.get('x-tenant-oh-id')
        
        commodity_group = await self.commodity_group_repo.find_by_id(commodity_group_id)
        if not commodity_group:
            raise AppValidationError("Group not found.")
        
        deleted_commodity_group = await self.commodity_group_repo.mark_as_inactive(commodity_group)
        try:
            delete_status = await DeleteTypesenseCommodityCommand(commodity_group.tenant_commodity_id,oh_tenant_id).run()
        except:
            pass
        return DeactivateCommodityGroupResponse.model_validate({"commodity_group_id": deleted_commodity_group.id})
