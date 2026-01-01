from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, and_, Select, cast, Integer, String

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.margins.models.margin import Margin
from app.services.margins.schemas.margin import MarginCreate, MarginRead, MarginState

class MarginRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=Margin)

    async def create_margin(self, dto: MarginCreate) -> MarginRead:
        margin = Margin(**dto.to_dict())
        try:
            await self.add_and_flush(margin)
            margin_dict = margin.to_dict()
            return MarginRead.model_validate(margin_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to create margin", details={"error": str(e)})

    async def mark_as_discontinued(self, margin: Margin) -> MarginRead:
        """ Mark a margin as discontinued when it has been discontinued"""
        margin.state = MarginState.DISCONTINUED.value
        updated_margin = await self.update_columns(margin)

        return MarginRead.model_validate(updated_margin)

    async def find_existing_margin_by_scope(
        self,
        margin_type: str,
        service_type: str,
        margin_applicability: str,
        rate_type: str | None,
        rate_owning_tenant_entity_ids: list[int] | None = None,
        all_entities_selected: bool = False
    ) -> Margin | None:
        """Check if a margin already exists with the same scope and overlapping entity IDs."""
        conditions = [
            Margin.margin_type == margin_type,
            Margin.service_type == service_type,
            Margin.margin_applicability == margin_applicability,
            Margin.rate_type == rate_type,
            Margin.state == MarginState.ACTIVE.value,
            Margin.all_entities_selected == all_entities_selected
        ]

        if rate_owning_tenant_entity_ids:
            overlap_conditions = [Margin.rate_owning_tenant_entity_ids.any(entity_id) for entity_id in rate_owning_tenant_entity_ids]
            conditions.append(or_(*overlap_conditions))

        query = select(Margin).where(and_(*conditions))
        result = await self.db_session.execute(query)
        return result.scalars().all()

    @staticmethod
    def apply_id_filter(query: Select, id: int | str) -> Select:
        if id:
            return query.where(cast(Margin.id, String).ilike(f"%{id}%"))
        return query

    @staticmethod
    def apply_rate_owning_tenant_entity_ids_filter(query: Select, rate_owning_tenant_entity_ids: list[int] | None) -> Select:
        if rate_owning_tenant_entity_ids:
            overlap_conditions = [Margin.rate_owning_tenant_entity_ids.any(entity_id) for entity_id in rate_owning_tenant_entity_ids]
            return query.where(or_(*overlap_conditions, Margin.all_entities_selected == True))
        return query
