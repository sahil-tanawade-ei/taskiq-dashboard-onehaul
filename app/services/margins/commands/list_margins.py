from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models.margin import Margin
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.list_margins import (
    DirectFilterFields,
    IndirectFilterFields,
    ListMarginsRequestDto,
    ListMarginsResponseDto,
)
from app.services.margins.schemas.margin import MarginReadSummary
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.users.schemas.user_schema import UserReadSummary


class ListMargins(AsyncBaseCommand):
    def __init__(self, request_dto: ListMarginsRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session=db_session)

    async def execute(self) -> ListMarginsResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by or "id"
        sort_order = self.request_dto.sort_order or "desc"

        query = select(Margin)
        query = query.options(selectinload(Margin.added_by_user))

        query = self.margin_repo.apply_direct_filter(
            query, filters, allowed_fields = DirectFilterFields.model_fields.keys()
        )

        query = self.margin_repo.apply_indirect_filter(
            query, filters, allowed_fields = IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.margin_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit) 

        query = self.margin_repo.apply_sorting(query, sort_by, sort_order)

        margins = await self.margin_repo.execute_query(query=query)

        # Collect entity IDs only from margins that don't have all_entities_selected = True
        all_entity_ids = set()
        for margin in margins:
            if margin.rate_owning_tenant_entity_ids and not margin.all_entities_selected:
                all_entity_ids.update(margin.rate_owning_tenant_entity_ids)

        entity_id_to_name = {}
        if all_entity_ids:
            entity_query = select(TenantEntity).where(
                TenantEntity.id.in_(list(all_entity_ids))
            )
            entity_result = await self.db_session.execute(entity_query)
            entities = entity_result.scalars().all()
            entity_id_to_name = {entity.id: entity.short_name for entity in entities}

        margin_data = []
        for margin in margins:
            margin_dict = {
                "id": margin.id,
                "service_type": margin.service_type,
                "margin_type": margin.margin_type,
                "margin_applicability": margin.margin_applicability,
                "rate_type": margin.rate_type,
                "state": margin.state,
                "all_entities_selected": margin.all_entities_selected,
                "created_at": margin.created_at,
                "is_default": margin.is_default,
            }

            if margin.rate_owning_tenant_entity_ids and not margin.all_entities_selected:
                margin_dict["rate_owning_tenant_entities"] = [
                    {"id": entity_id, "name": entity_id_to_name.get(entity_id)}
                    for entity_id in margin.rate_owning_tenant_entity_ids
                    if entity_id_to_name.get(entity_id) is not None
                ]
            else:
                margin_dict["rate_owning_tenant_entities"] = []

            if margin.added_by_user:
                margin_dict["added_by_user"] = UserReadSummary.model_validate(margin.added_by_user).to_dict()
            else:
                margin_dict["added_by_user"] = {}

            margin_data.append(MarginReadSummary.model_validate(margin_dict))

        return ListMarginsResponseDto(
            data = margin_data,
            total_count = total_count,
            page = page,
            page_limit = page_limit,
            total_pages = (total_count + page_limit - 1) // page_limit,
        )
