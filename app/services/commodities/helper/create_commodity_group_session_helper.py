from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.commodity_enums import (
    TenantCommodityGroupMappingSessionDataFormat,
    TenantCommodityGroupMappingSessionState,
    TenantCommodityGroupMappingSessionType,
)
from app.services.commodities.commands.create_commodity_group_mapping_session import (
    CreateCommodityGroupSession,
)
from app.services.commodities.schemas.create_commodity_group_session import (
    CreateCommodityGroupSessionRequest,
    CreateCommodityGroupSessionResponse,
)


async def _create_commodity_group_session(
    db_session: AsyncSession,
    commodity_group_id: int,
    session_type: TenantCommodityGroupMappingSessionType,
    session_state: TenantCommodityGroupMappingSessionState,
    data_format: TenantCommodityGroupMappingSessionDataFormat = TenantCommodityGroupMappingSessionDataFormat.MANUAL,
) -> CreateCommodityGroupSessionResponse:
    create_dto = CreateCommodityGroupSessionRequest.model_validate(
        {
            "commodity_group_id": commodity_group_id,
            "session_type": session_type,
            "data_format": data_format,
            "content": {"data": None},
            "state": session_state,
        }
    )
    return await CreateCommodityGroupSession(db_session=db_session, request_dto=create_dto).run()
