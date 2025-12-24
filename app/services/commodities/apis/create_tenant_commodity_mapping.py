from starlette.requests import Request

from app.constants.enums.commodity_enums import (
    TenantCommodityGroupMappingSessionDataFormat,
    TenantCommodityGroupMappingSessionState,
    TenantCommodityGroupMappingSessionType,
)
from app.core.error_handler import AppValidationError
from app.db.transaction import transaction
from app.services.commodities.commands.create_tenant_commodity_mapping import (
    CreateTenantCommodityMapping,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.helper.create_commodity_group_session_helper import (
    _create_commodity_group_session,
)
from app.services.commodities.schemas.create_tenant_commodity_mapping import (
    CreateTenantCommodityMappingRequest,
    CreateTenantCommodityMappingResponse,
)

router = CommodityApiRouter()


@router.post("/create_tenant_commodity_group_mapping", response_model=CreateTenantCommodityMappingResponse)
async def create_tenant_commodity_group_mapping(
    request: Request, request_dto: CreateTenantCommodityMappingRequest
):
    db_session = request.state.db_session
    async with transaction(db_session):
        try:
            commodity_group_session = await _create_commodity_group_session(
                db_session=db_session,
                commodity_group_id=request_dto.commodity_group_id,
                session_type=TenantCommodityGroupMappingSessionType.CREATION,
                session_state=TenantCommodityGroupMappingSessionState.IN_PROGRESS,
                data_format=TenantCommodityGroupMappingSessionDataFormat.MANUAL.value,
            )
            commodity_group_session_id = commodity_group_session.id
            request_dto.session_id = commodity_group_session_id
            # command = await CreateTenantCommodityMapping(request_dto=request_dto, db_session=db_session).run()
            CreateTenantCommodityMapping.delay(request_data=request_dto.to_dict())
            return CreateTenantCommodityMappingResponse
        except Exception as E:
            raise AppValidationError(message=f"Error in creating Session {E}")
