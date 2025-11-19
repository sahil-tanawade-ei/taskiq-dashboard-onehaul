from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.commodity_enums import CommodityLevelMappings
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.tenant_commodity_mapping_repository import TenantCommodityMappingRepository
from app.services.commodities.repositories.tenant_commodity_repository import TenantCommodityRepository
from app.services.commodities.schemas.update_tenant_commodity_group_mapping import (
    UpdateTenantCommodityMappingRequest,
    UpdateTenantCommodityMappingResponse,
    UpdateTenantCommodityMappingRead,
    UnselectTenantCommodityMappingRead
)
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState, TenantCommodityType, TenantCommodityGroupsState


class CreateTenantCommodityMapping(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantCommodityMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.mapping_repo = TenantCommodityMappingRepository(db_session=db_session)
        self.commodity_repo = TenantCommodityRepository(db_session=db_session)
        self.commodity_group_id = int()
        self._ref_rows_map = {}

    async def execute(self) -> UpdateTenantCommodityMappingResponse:
        try:
            group_id = int(self.request_dto.commodity_group_id)
            self.commodity_group_id = group_id

            mapping_payload = self.request_dto.mappings or {}

            mapping_section = mapping_payload.get("section") or {}
            mapping_chapter = mapping_payload.get("chapter") or {}
            mapping_heading = mapping_payload.get("heading") or {}
            mapping_sub_heading = mapping_payload.get("sub_heading") or {}

            collect_partials = []
            collect_all_commodities: list[UpdateTenantCommodityMappingRead] = []
            collect_unselected_commodities : list[UnselectTenantCommodityMappingRead] = []

            if mapping_section:
                mapping_section_all = mapping_section.all_selected_ids if getattr(mapping_section, "all_selected_ids", None) else []
                mapping_section_partial = mapping_section.partial_selected_ids if getattr(mapping_section, "partial_selected_ids", None) else []
                mapping_section_unselected= mapping_section.unselected_ids if getattr(mapping_section, "unselected_ids", None) else []

                if mapping_section_all:
                    section_ids = await self.create_commodities(mapping_section_all, TenantCommodityMappingSelectionState.ALL_SELECTED)
                    collect_all_commodities.extend(section_ids)
                if mapping_section_partial:
                    collect_partials.append(mapping_section_partial)
                if mapping_section_unselected:
                    unselected_section_ids = await self.remove_commodities(mapping_section_unselected, TenantCommodityType.SECTION)
                    collect_unselected_commodities.extend(unselected_section_ids)

            if mapping_chapter:
                mapping_chapter_all = mapping_chapter.all_selected_ids if getattr(mapping_chapter, "all_selected_ids", None) else []
                mapping_chapter_partial = mapping_chapter.partial_selected_ids if getattr(mapping_chapter, "partial_selected_ids", None) else []
                mapping_chapter_unselected = mapping_chapter.unselected_ids if getattr(mapping_chapter, "unselected_ids", None) else []

                if mapping_chapter_all:
                    chapter_ids = await self.create_commodities(mapping_chapter_all, TenantCommodityMappingSelectionState.ALL_SELECTED)
                    collect_all_commodities.extend(chapter_ids)
                if mapping_chapter_partial:
                    collect_partials.append(mapping_chapter_partial)
                if mapping_chapter_unselected:
                    unselected_chapter_ids = await self.remove_commodities(mapping_chapter_unselected, TenantCommodityType.CHAPTER)
                    collect_unselected_commodities.extend(unselected_chapter_ids)

            if mapping_heading:
                mapping_heading_all = mapping_heading.all_selected_ids if getattr(mapping_heading, "all_selected_ids", None) else []
                mapping_heading_partial = mapping_heading.partial_selected_ids if getattr(mapping_heading, "partial_selected_ids", None) else []
                mapping_heading_unselected = mapping_heading.unselected_ids if getattr(mapping_heading, "unselected_ids", None) else []

                if mapping_heading_all:
                    heading_ids = await self.create_commodities(mapping_heading_all, TenantCommodityMappingSelectionState.ALL_SELECTED)
                    collect_all_commodities.extend(heading_ids)
                if mapping_heading_partial:
                    collect_partials.append(mapping_heading_partial)
                if mapping_heading_unselected:
                    unselected_heading_ids = await self.remove_commodities(mapping_heading_unselected, TenantCommodityType.HEADING)
                    collect_unselected_commodities.extend(unselected_heading_ids)

            if mapping_sub_heading:
                mapping_sub_heading_all = mapping_sub_heading.all_selected_ids if getattr(mapping_sub_heading, "all_selected_ids", None) else []
                mapping_sub_heading_partial = mapping_sub_heading.partial_selected_ids if getattr(mapping_sub_heading, "partial_selected_ids", None) else []
                mapping_sub_heading_unselected = mapping_sub_heading.unselected_ids if getattr(mapping_sub_heading, "unselected_ids", None) else []

                if mapping_sub_heading_all:
                    sub_heading_ids = await self.create_commodities(mapping_sub_heading_all, TenantCommodityMappingSelectionState.ALL_SELECTED)
                    collect_all_commodities.extend(sub_heading_ids)
                if mapping_sub_heading_partial:
                    collect_partials.append(mapping_sub_heading_partial)
                if mapping_sub_heading_unselected:
                    unselected_sub_heading_ids = await self.remove_commodities(mapping_sub_heading_unselected, TenantCommodityType.SUB_HEADING)
                    collect_unselected_commodities.extend(unselected_sub_heading_ids)

            if collect_partials:
                flat_ids = []
                for p in collect_partials:
                    if isinstance(p, list):
                        flat_ids.extend(p)
                    else:
                        flat_ids.append(p)
                partial_ids = await self.create_commodities(flat_ids, TenantCommodityMappingSelectionState.PARTIALLY_SELECTED)
                collect_all_commodities.extend(partial_ids)

            created_count = 0
            reactivated_count = 0
            skipped_count = 0
            removed_count = len(collect_unselected_commodities) if collect_unselected_commodities else 0
            
            if collect_all_commodities:
                upsert_res = await self.mapping_repo.create_or_upsert_mappings(collect_all_commodities)
                created_count = upsert_res.get("created_count", 0) or 0
                reactivated_count = upsert_res.get("reactivated_count", 0) or 0
                skipped_count = upsert_res.get("skipped_count", 0) or 0


            return UpdateTenantCommodityMappingResponse.model_validate({
                "created_count": created_count,
                "skipped_count": skipped_count,
                "reactivated_count": reactivated_count,
                "removed_count": removed_count
            })
        except Exception:
            raise

    async def create_commodities(self, ids: list[int], state: TenantCommodityMappingSelectionState) -> list[int]:
        if not ids:
            return []
        
        mapping_commodities = []
        result: list[UpdateTenantCommodityMappingRead] = []

        if state == TenantCommodityMappingSelectionState.ALL_SELECTED:
            for id in ids:
                commodity = await self.commodity_repo.find_by_id(id)
                if commodity.level == CommodityLevelMappings.SECTION.value:
                    query = select(TenantCommodity).where(TenantCommodity.section == commodity.section)
                    mapping_commodities = await self.commodity_repo.execute_query(query)
                elif commodity.level == CommodityLevelMappings.CHAPTER.value:
                    query = select(TenantCommodity).where(
                            TenantCommodity.section == commodity.section,
                            TenantCommodity.chapter == commodity.chapter,
                        )
                    mapping_commodities = await self.commodity_repo.execute_query(query)
                elif commodity.level == CommodityLevelMappings.HEADING.value:
                    query = select(TenantCommodity).where(
                            TenantCommodity.section == commodity.section,
                            TenantCommodity.chapter == commodity.chapter,
                            TenantCommodity.heading == commodity.heading
                        )
                    mapping_commodities = await self.commodity_repo.execute_query(query)
                elif commodity.level == CommodityLevelMappings.SUB_HEADING.value:
                    query = select(TenantCommodity).where(
                            TenantCommodity.section == commodity.section,
                            TenantCommodity.chapter == commodity.chapter,
                            TenantCommodity.heading == commodity.heading,
                            TenantCommodity.sub_heading == commodity.sub_heading
                        )
                    mapping_commodities = await self.commodity_repo.execute_query(query)
                    
                for commodity in mapping_commodities:
                    child_id = getattr(commodity, "id", None)
                    if child_id is None:
                        continue
                    dto = {
                        "tenant_commodity_group_id": self.commodity_group_id,
                        "child_tenant_commodity_id": int(child_id),
                        "state": TenantCommodityGroupsState.ACTIVE,
                    }
                    result.append(UpdateTenantCommodityMappingRead.model_validate(dto))

        elif state == TenantCommodityMappingSelectionState.PARTIALLY_SELECTED:
            for id in ids:
                commodity = await self.commodity_repo.find_by_id(id)
                dto = {
                    "tenant_commodity_group_id": self.commodity_group_id,
                    "child_tenant_commodity_id": int(commodity.id),
                    "state": TenantCommodityGroupsState.ACTIVE,
                }
                result.append(UpdateTenantCommodityMappingRead.model_validate(dto))
        return result

    async def remove_commodities(self, ids: list[int], type: TenantCommodityType) -> list[UnselectTenantCommodityMappingRead]:
        if not ids:
            return []

        all_child_ids: set[int] = set()

        for id_ in ids:
            commodity = await self.commodity_repo.find_by_id(id_)
            if not commodity:
                continue

            if type == TenantCommodityType.SECTION:
                q = (
                    select(TenantCommodityMapping.child_tenant_commodity_id)
                    .select_from(TenantCommodityMapping)
                    .join(
                        TenantCommodity,
                        TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id,
                    )
                    .where(
                        TenantCommodity.section == commodity.section,
                        TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
                        TenantCommodityMapping.is_deleted == False,
                    )
                )

            elif type == TenantCommodityType.CHAPTER:
                q = (
                    select(TenantCommodityMapping.child_tenant_commodity_id)
                    .select_from(TenantCommodityMapping)
                    .join(
                        TenantCommodity,
                        TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id,
                    )
                    .where(
                        TenantCommodity.section == commodity.section,
                        TenantCommodity.chapter == commodity.chapter,
                        TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
                        TenantCommodityMapping.is_deleted == False,
                    )
                )

            elif type == TenantCommodityType.HEADING:
                q = (
                    select(TenantCommodityMapping.child_tenant_commodity_id)
                    .select_from(TenantCommodityMapping)
                    .join(
                        TenantCommodity,
                        TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id,
                    )
                    .where(
                        TenantCommodity.section == commodity.section,
                        TenantCommodity.chapter == commodity.chapter,
                        TenantCommodity.heading == commodity.heading,
                        TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
                        TenantCommodityMapping.is_deleted == False,
                    )
                )

            else:
                q = (
                    select(TenantCommodityMapping.child_tenant_commodity_id)
                    .where(
                        TenantCommodityMapping.child_tenant_commodity_id == commodity.id,
                        TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
                        TenantCommodityMapping.is_deleted == False,
                    )
                )

            rows = await self.mapping_repo.execute_query(q)

            for cid in rows:
                all_child_ids.add(int(cid))

        if not all_child_ids:
            return []

        fetch_q = select(TenantCommodityMapping).where(
            TenantCommodityMapping.child_tenant_commodity_id.in_(list(all_child_ids)),
            TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
            TenantCommodityMapping.is_deleted == False,
        )
        mappings = await self.mapping_repo.execute_query(fetch_q)

        unselected: list[UnselectTenantCommodityMappingRead] = []

        for m in mappings:
            m.state = TenantCommodityGroupsState.INACTIVE.value
            await self.mapping_repo.update_columns(m)

            dto = {"id": self.commodity_group_id}
            unselected.append(UnselectTenantCommodityMappingRead.model_validate(dto))

        return unselected