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
from app.services.commodities.schemas.update_tenant_commodity_group_mapping import (
    UpdateTenantCommodityMappingRequest,
    UpdateTenantCommodityMappingResponse,
)

router = CommodityApiRouter()


@router.post("/update_tenant_commodity_group_mapping", response_model=UpdateTenantCommodityMappingResponse)
async def update_tenant_commodity_group_mapping(
    request: Request, request_dto: UpdateTenantCommodityMappingRequest
):
    try:
        db_session = request.state.db_session
        async with transaction(db_session):
            commodity_group_session = await _create_commodity_group_session(
                    db_session=db_session,
                    commodity_group_id=request_dto.commodity_group_id,
                    session_type=TenantCommodityGroupMappingSessionType.UPDATE,
                    session_state=TenantCommodityGroupMappingSessionState.IN_PROGRESS,
                    data_format=TenantCommodityGroupMappingSessionDataFormat.MANUAL.value,
                )
            commodity_group_session_id = commodity_group_session.id
            request_dto.session_id = commodity_group_session_id
            CreateTenantCommodityMapping.delay(request_data=request_dto.to_dict())
            # command = CreateTenantCommodityMapping(request_dto=request_dto, db_session=db_session)
            return UpdateTenantCommodityMappingResponse
    except Exception as E:
        raise AppValidationError(message=f"Error in creating Session {E}")