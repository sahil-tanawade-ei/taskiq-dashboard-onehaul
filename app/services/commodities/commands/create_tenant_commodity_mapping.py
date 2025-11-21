from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.commodity_enums import CommodityLevelMappings, CommodityGroupServicesMapped
from utility_app.services.commodities.schemas.create_commodity import CreateCommodityRequest, CreateCommodityResponse
from utility_app.services.commodities.commands.create_commodity import CreateCommodity
from utility_app.services.commodities.helper.bulk_index_commodities import bulk_index_commodities
from utility_app.constants.enums.typesense_enums import COMMODITIES
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.tenant_commodity_mapping_repository import TenantCommodityMappingRepository
from app.services.commodities.repositories.tenant_commodity_repository import TenantCommodityRepository
from app.services.commodities.repositories.commodity_group_repository import CommodityGroupRepository
from app.services.commodities.schemas.update_tenant_commodity_group_mapping import (
    UpdateTenantCommodityMappingRequest,
    UpdateTenantCommodityMappingResponse,
    UpdateTenantCommodityMappingRead,
    UnselectTenantCommodityMappingRead
)
from app.services.commodities.schemas.create_tenant_commodity import (
    CreateTenantCommodityRequest,
    CreateTenantCommodityResponse,
)
from app.services.commodities.commands.create_tenant_commodity import CreateTenantCommodity
from app.services.commodities.commands.update_commodity_group_mapping_session import UpdateCommodityGroupSession
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.commodities.models.tenant_commodity_groups import TenantCommodityGroups
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.commodities.schemas.update_commodity_group_session import UpdateCommodityGroupSessionRequest
from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState, TenantCommodityType, TenantCommodityGroupsState, TenantCommodityGroupMappingSessionState
from app.core.request_context import get_context_headers
from app.services.commodities.commands.index_typesense_commodities import IndexTypesenseCommodities
class CreateTenantCommodityMapping(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantCommodityMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        context_headers = get_context_headers()
        self.request_dto = request_dto
        self.mapping_repo = TenantCommodityMappingRepository(db_session=db_session)
        self.commodity_repo = TenantCommodityRepository(db_session=db_session)
        self.commodity_group_repo = CommodityGroupRepository(db_session=db_session)
        self.commodity_group_id = int(request_dto.commodity_group_id)
        self.parent_commodity_id = int()
        self.x_tenant = context_headers.get('x-tenant')
        self.tenant_id = context_headers.get('tenant_id')
        self.tenant_entity_id = context_headers.get('tenant_entity_id')
        self._ref_rows_map = {}

    async def execute(self) -> UpdateTenantCommodityMappingResponse:
        try:
            try:
              commodity_group = await self.create_tenant_commodity()
              self.parent_commodity_id = commodity_group.tenant_commodity_id
            except Exception:
                raise
            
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
            
            if self.request_dto.session_id:
                update_dto = UpdateCommodityGroupSessionRequest.model_validate(
                    {
                        "id": self.request_dto.session_id,
                        "state": TenantCommodityGroupMappingSessionState.ACTIVE,
                    }
                )
                await UpdateCommodityGroupSession(db_session=self.db_session, request_dto=update_dto).run()
                await self.db_session.commit()
            
            return UpdateTenantCommodityMappingResponse.model_validate({
                "created_count": created_count,
                "skipped_count": skipped_count,
                "reactivated_count": reactivated_count,
                "removed_count": removed_count
            })
        except Exception as e:
            try:
                if self.request_dto.session_id:
                    update_dto = UpdateCommodityGroupSessionRequest.model_validate(
                        {
                            "id": self.request_dto.session_id,
                            "content": {"data": {"error": str(e)}},
                            "state": TenantCommodityGroupMappingSessionState.FAILED,
                        }
                    )
                    await UpdateCommodityGroupSession(db_session=self.db_session, request_dto=update_dto).run()
                    await self.db_session.commit()
            except Exception:
                pass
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
                        "parent_tenant_commodity_id": int(self.parent_commodity_id),
                        "state": TenantCommodityGroupsState.ACTIVE,
                    }
                    result.append(UpdateTenantCommodityMappingRead.model_validate(dto))

        elif state == TenantCommodityMappingSelectionState.PARTIALLY_SELECTED:
            for id in ids:
                commodity = await self.commodity_repo.find_by_id(id)
                dto = {
                    "tenant_commodity_group_id": self.commodity_group_id,
                    "child_tenant_commodity_id": int(commodity.id),
                    "parent_tenant_commodity_id": int(self.parent_commodity_id),
                    "state": TenantCommodityGroupsState.ACTIVE,
                }
                result.append(UpdateTenantCommodityMappingRead.model_validate(dto))
        return result

    async def remove_commodities(self, ids: list[int], type: TenantCommodityType) -> list[UnselectTenantCommodityMappingRead]:
        if not ids:
            return []

        ids_to_fetch = list({int(i) for i in ids if i is not None})
        if not ids_to_fetch:
            return []

        q_fetch_commodities = select(TenantCommodity).where(TenantCommodity.id.in_(ids_to_fetch))
        commodities = await self.commodity_repo.execute_query(q_fetch_commodities)
        if not commodities:
            return []

        or_clauses = []
        direct_leaf_ids: set[int] = set()
        for c in commodities:
            sec = getattr(c, "section", None)
            chap = getattr(c, "chapter", None)
            hd = getattr(c, "heading", None)

            if type == TenantCommodityType.SECTION:
                if sec is not None:
                    or_clauses.append(and_(TenantCommodity.section == sec))
            elif type == TenantCommodityType.CHAPTER:
                if sec is not None and chap is not None:
                    or_clauses.append(and_(TenantCommodity.section == sec, TenantCommodity.chapter == chap))
            elif type == TenantCommodityType.HEADING:
                if sec is not None and chap is not None and hd is not None:
                    or_clauses.append(and_(TenantCommodity.section == sec, TenantCommodity.chapter == chap, TenantCommodity.heading == hd))
            else:
                cid = getattr(c, "id", None)
                if cid is not None:
                    direct_leaf_ids.add(int(cid))

        if not or_clauses and not direct_leaf_ids:
            return []

        conds = [
            TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
            TenantCommodityMapping.is_deleted == False,
        ]

        where_parts = []
        if or_clauses:
            where_parts.append(or_(*or_clauses))
        if direct_leaf_ids:
            where_parts.append(TenantCommodityMapping.child_tenant_commodity_id.in_(list(direct_leaf_ids)))

        q_child_ids = (
            select(TenantCommodityMapping.child_tenant_commodity_id)
            .select_from(TenantCommodityMapping)
            .join(TenantCommodity, TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id)
            .where(*conds, or_(*where_parts))
            .distinct()
        )
        child_rows = await self.mapping_repo.execute_query(q_child_ids)
        child_ids = [int(r) for r in child_rows] if child_rows else []
        if not child_ids:
            return []

        q_active_count = (
            select(func.count(TenantCommodityMapping.id))
            .where(
                TenantCommodityMapping.child_tenant_commodity_id.in_(child_ids),
                TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
                TenantCommodityMapping.is_deleted == False,
                TenantCommodityMapping.state == TenantCommodityGroupsState.ACTIVE.value,
            )
        )
        active_count_res = await self.mapping_repo.execute_query(q_active_count)
        removed_children_count = int(active_count_res[0]) if active_count_res else 0

        await self.mapping_repo.bulk_update_mappings_state(child_ids, self.commodity_group_id, TenantCommodityGroupsState.INACTIVE.value)

        q_agg_active = (
            select(
                TenantCommodity.section,
                TenantCommodity.chapter,
                TenantCommodity.heading,
                func.count(TenantCommodityMapping.id).label("active_count")
            )
            .select_from(TenantCommodityMapping)
            .join(TenantCommodity, TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id)
            .where(
                TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
                TenantCommodityMapping.is_deleted == False,
                TenantCommodityMapping.state == TenantCommodityGroupsState.ACTIVE.value,
            )
            .group_by(TenantCommodity.section, TenantCommodity.chapter, TenantCommodity.heading)
        )
        agg_rows = await self.mapping_repo.execute_query_all(q_agg_active)
        # agg_rows = agg_res.all() 
        
        have_active_headings = {(r[0], r[1], r[2]) for r in agg_rows if r[0] is not None and r[1] is not None and r[2] is not None}
        have_active_chapters = {(r[0], r[1]) for r in agg_rows if r[0] is not None and r[1] is not None}
        have_active_sections = {r[0] for r in agg_rows if r[0] is not None}

        heading_candidates = {(c.section, c.chapter, c.heading) for c in commodities if c.section and c.chapter and c.heading}
        chapter_candidates = {(c.section, c.chapter) for c in commodities if c.section and c.chapter}
        section_candidates = {c.section for c in commodities if c.section}

        to_deactivate_headings = {k for k in heading_candidates if k not in have_active_headings}
        to_deactivate_chapters = {k for k in chapter_candidates if k not in have_active_chapters}
        to_deactivate_sections = {s for s in section_candidates if s not in have_active_sections}

        parent_ids_to_deactivate: set[int] = set()

        if to_deactivate_headings:
            or_h = [and_(TenantCommodity.section == s, TenantCommodity.chapter == ch, TenantCommodity.heading == hd) for s, ch, hd in to_deactivate_headings]
            q = select(TenantCommodity.id).where(or_(*or_h), TenantCommodity.level == CommodityLevelMappings.HEADING.value)
            rows = await self.commodity_repo.execute_query(q)
            for r in rows:
                parent_ids_to_deactivate.add(int(r))

        if to_deactivate_chapters:
            or_c = [and_(TenantCommodity.section == s, TenantCommodity.chapter == ch, TenantCommodity.heading.is_(None)) for s, ch in to_deactivate_chapters]
            q = select(TenantCommodity.id).where(or_(*or_c), TenantCommodity.level == CommodityLevelMappings.CHAPTER.value)
            rows = await self.commodity_repo.execute_query(q)
            for r in rows:
                parent_ids_to_deactivate.add(int(r))

        if to_deactivate_sections:
            q = select(TenantCommodity.id).where(
                TenantCommodity.section.in_(list(to_deactivate_sections)),
                TenantCommodity.chapter.is_(None),
                TenantCommodity.heading.is_(None),
                TenantCommodity.level == CommodityLevelMappings.SECTION.value,
            )
            rows = await self.commodity_repo.execute_query(q)
            for r in rows:
                parent_ids_to_deactivate.add(int(r))

        removed_parents_count = 0
        if parent_ids_to_deactivate:
            parent_ids_list = list(parent_ids_to_deactivate)
            q_parent_active_count = (
                select(func.count(TenantCommodityMapping.id))
                .where(
                    TenantCommodityMapping.child_tenant_commodity_id.in_(parent_ids_list),
                    TenantCommodityMapping.tenant_commodity_group_id == self.commodity_group_id,
                    TenantCommodityMapping.is_deleted == False,
                    TenantCommodityMapping.state == TenantCommodityGroupsState.ACTIVE.value,
                )
            )
            parent_active_res = await self.mapping_repo.execute_query(q_parent_active_count)
            removed_parents_count = int(parent_active_res[0]) if parent_active_res else 0

            await self.mapping_repo.bulk_update_mappings_state(parent_ids_list, self.commodity_group_id, TenantCommodityGroupsState.INACTIVE.value)

        total_removed_count = removed_children_count + removed_parents_count

        unselected: list[UnselectTenantCommodityMappingRead] = []
        for _ in range(total_removed_count):
            unselected.append(UnselectTenantCommodityMappingRead.model_validate({"id": self.commodity_group_id}))

        return unselected

    async def create_tenant_commodity(self) -> TenantCommodityGroups:
        commodities_collection = COMMODITIES.COLLECTION_NAME.value
        commodity_group = await self.commodity_group_repo.find_by_id(self.commodity_group_id)
        
        if commodity_group.tenant_commodity_id is None:
            create_commodity = CreateTenantCommodityRequest.model_validate({
                "code": commodity_group.name,
                "description": commodity_group.description,
                "code_type": "group",
                "code_source": str(self.x_tenant),
                "tenant_id": commodity_group.tenant_id,
                "tenant_entity_id": commodity_group.tenant_entity_id,
                "tags": commodity_group.tags,
                "level": CommodityLevelMappings.GROUP.value,
                "services_mapped": commodity_group.services_mapped,
            })
            
            create_commodity_cmd = CreateTenantCommodity(
                db_session=self.db_session,
                request_dto=create_commodity
            )

            tenant_commodity_response = await create_commodity_cmd.execute()
            commodity_group.tenant_commodity_id = tenant_commodity_response.id
            commodity_group.state = TenantCommodityGroupsState.ACTIVE.value
            commodity_group = await self.commodity_group_repo.update_and_flush(commodity_group)  
            await IndexTypesenseCommodities(db_session=self.db_session, commodity_id= tenant_commodity_response.id).run()
        return commodity_group