from sqlalchemy import select, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.commodity_enums import CommodityLevelMappings
from app.core.error_handler import AppDatabaseError, AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.tenant_commodity_mapping_repository import TenantCommodityMappingRepository
from app.services.commodities.repositories.tenant_commodity_repository import TenantCommodityRepository
from app.services.commodities.schemas.create_tenant_commodity_mapping import (
    CreateTenantCommodityMappingRequest,
    CreateTenantCommodityMappingResponse,
    CreateTenantCommodityMappingRead,
    CommodityNode
)
from app.services.commodities.schemas.tenant_commodity_mapping_schema import TenantCommodityMappingCreate
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState, TenantCommodityType, TenantCommodityGroupsState


class CreateTenantCommodityMapping(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantCommodityMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.mapping_repo = TenantCommodityMappingRepository(db_session=db_session)
        self.commodity_repo = TenantCommodityRepository(db_session=db_session)
        self.commodity_group_id = int()
        self._ref_rows_map = {}

    async def execute(self) -> CreateTenantCommodityMappingResponse:
        try:
            group_id = int(self.request_dto.commodity_group_id)
            self.commodity_group_id = group_id

            mapping_payload = self.request_dto.mappings or {}

            mapping_section = mapping_payload.get("section") or {}
            mapping_chapter = mapping_payload.get("chapter") or {}
            mapping_heading = mapping_payload.get("heading") or {}
            mapping_sub_heading = mapping_payload.get("sub_heading") or {}

            collect_partials = []
            collect_all_commodities: list[CreateTenantCommodityMappingRead] = []
            
            if mapping_section:
                mapping_section_all = mapping_section.all_selected_ids if getattr(mapping_section, "all_selected_ids", None) else []
                mapping_section_partial = mapping_section.partial_selected_ids if getattr(mapping_section, "partial_selected_ids", None) else []

                if mapping_section_all:
                    section_ids = await self.create_commodities(mapping_section_all, TenantCommodityMappingSelectionState.ALL_SELECTED)
                    collect_all_commodities.extend(section_ids)
                if mapping_section_partial:
                        collect_partials.append(mapping_section_partial)

            if mapping_chapter:
                mapping_chapter_all = mapping_chapter.all_selected_ids if getattr(mapping_chapter, "all_selected_ids", None) else []
                mapping_chapter_partial = mapping_chapter.partial_selected_ids if getattr(mapping_chapter, "partial_selected_ids", None) else []

                if mapping_chapter_all:
                    chapter_ids = await self.create_commodities(mapping_chapter_all, TenantCommodityMappingSelectionState.ALL_SELECTED)
                    collect_all_commodities.extend(chapter_ids)
                if mapping_chapter_partial:
                        collect_partials.append(mapping_chapter_partial)

            if mapping_heading:
                mapping_heading_all = mapping_heading.all_selected_ids if getattr(mapping_heading, "all_selected_ids", None) else []
                mapping_heading_partial = mapping_heading.partial_selected_ids if getattr(mapping_heading, "partial_selected_ids", None) else []

                if mapping_heading_all:
                    heading_ids = await self.create_commodities(mapping_heading_all, TenantCommodityMappingSelectionState.ALL_SELECTED)
                    collect_all_commodities.extend(heading_ids)
                if mapping_heading_partial:
                        collect_partials.append(mapping_heading_partial)

            if mapping_sub_heading:
                mapping_sub_heading_all = mapping_sub_heading.all_selected_ids if getattr(mapping_sub_heading, "all_selected_ids", None) else []
                mapping_sub_heading_partial = mapping_sub_heading.partial_selected_ids if getattr(mapping_sub_heading, "partial_selected_ids", None) else []

                if mapping_sub_heading_all:
                    sub_heading_ids = await self.create_commodities(mapping_sub_heading_all, TenantCommodityMappingSelectionState.ALL_SELECTED)
                    collect_all_commodities.extend(sub_heading_ids)
                if mapping_sub_heading_partial:
                        collect_partials.append(mapping_sub_heading_partial)

            if collect_partials:
                flat_ids = []
                for p in collect_partials:
                    if isinstance(p, list):
                        flat_ids.extend(p)
                    else:
                        flat_ids.append(p)
                partial_ids = await self.create_commodities(flat_ids, TenantCommodityMappingSelectionState.PARTIALLY_SELECTED)
                collect_all_commodities.extend(partial_ids)
            print(collect_all_commodities)
            if collect_all_commodities:
                create_mappings = await self.mapping_repo.create_tenant_commodity_mapping(collect_all_commodities)
            print(create_mappings)
            return CreateTenantCommodityMappingResponse.model_validate({
                "created_count":len(create_mappings) if create_mappings else 0
            })
        except Exception:
            raise

    async def create_commodities(self, ids: list[int], state: TenantCommodityMappingSelectionState) -> list[int]:
        if not ids:
            return []
        
        mapping_commodities = []
        result: list[CreateTenantCommodityMappingRead] = []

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
                    result.append(CreateTenantCommodityMappingRead.model_validate(dto))

        elif state == TenantCommodityMappingSelectionState.PARTIALLY_SELECTED:
            for id in ids:
                commodity = await self.commodity_repo.find_by_id(id)
                dto = {
                    "tenant_commodity_group_id": self.commodity_group_id,
                    "child_tenant_commodity_id": int(commodity.id),
                    "state": TenantCommodityGroupsState.ACTIVE,
                }
                result.append(CreateTenantCommodityMappingRead.model_validate(dto))
        return result
