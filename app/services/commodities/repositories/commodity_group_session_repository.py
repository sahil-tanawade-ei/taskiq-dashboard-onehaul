from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.commodity_enums import TenantCommodityGroupMappingSessionState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.commodities.models.tenant_commodity_groups_mapping_sessions import (
    CommodityGroupMappingSessions,
)
from app.services.commodities.schemas.commodity_group_session import (
    CommodityGroupSessionCreate,
    CommodityGroupSessionRead,
    CommodityGroupSessionUpdate,
)


class CommodityGroupSessionRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=CommodityGroupMappingSessions)

    async def create(self, commodity_group_session: CommodityGroupSessionCreate) -> CommodityGroupSessionRead:
        try:
            commodity_group_session = CommodityGroupMappingSessions(**commodity_group_session.to_dict())
            await self.add_and_flush(commodity_group_session)
            return CommodityGroupSessionRead.model_validate(commodity_group_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def get_current_by_group_id(self, commodity_group_id: int) -> CommodityGroupSessionRead | None:
        try:
            query = (
                select(CommodityGroupMappingSessions).where(CommodityGroupMappingSessions.commodity_group_id == commodity_group_id).
                order_by(CommodityGroupMappingSessions.created_at.desc()).limit(1)
            )

            commodity_group_sessions = await self.execute_query(query)
            commodity_group_session = commodity_group_sessions[0] if commodity_group_sessions else None

            return CommodityGroupSessionRead.model_validate(commodity_group_session) if commodity_group_session else None
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
        

    async def update_commodity_group_session(
            self, commodity_group_session: CommodityGroupMappingSessions, update_dto: CommodityGroupSessionUpdate
    ) -> CommodityGroupSessionRead:
        try:

            for key, value in update_dto.to_dict(mode='python', exclude_unset=True).items():
                setattr(commodity_group_session, key, value)

            await self.update_and_flush(commodity_group_session)

            return CommodityGroupSessionRead.model_validate(commodity_group_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def update_commodity_group_session_state(
            self, commodity_group_session_id: int, new_state: TenantCommodityGroupMappingSessionState
    ) -> CommodityGroupSessionRead | None:
        try:
            commodity_group_session = await self.find_by_id(commodity_group_session_id)

            if not commodity_group_session:
                return None

            commodity_group_session.state = new_state.value
            await self.update_and_flush(commodity_group_session)

            return CommodityGroupSessionRead.model_validate(commodity_group_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

