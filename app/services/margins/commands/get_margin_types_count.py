from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.margin_enums import MarginState, MarginType
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models.margin import Margin
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.get_margin_types_count import GetMarginTypesCountResponse


class GetMarginTypesCount(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session)
        self.margin_repo = MarginRepository(db_session)

    async def execute(self) -> GetMarginTypesCountResponse:
        count_query = (
            select(
                Margin.margin_type,
                func.count(Margin.id).label("count")
            )
            .where(
                Margin.state == MarginState.ACTIVE.value
            )
            .group_by(Margin.margin_type)
        )

        result = await self.db_session.execute(count_query)
        counts_by_type = {row.margin_type: row.count for row in result.all()}

        base_count = counts_by_type.get(MarginType.BASE.value, 0)
        general_count = counts_by_type.get(MarginType.GENERAL.value, 0)
        demand_count = counts_by_type.get(MarginType.DEMAND.value, 0)
        total_count = base_count + general_count + demand_count

        return GetMarginTypesCountResponse(
            base_count=base_count,
            general_count=general_count,
            demand_count=demand_count,
            total_count=total_count
        )

