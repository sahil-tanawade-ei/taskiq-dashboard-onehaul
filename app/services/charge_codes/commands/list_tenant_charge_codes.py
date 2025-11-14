from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.constants.enums.global_enums import MaxPageLimit
from app.constants.enums.tenant_enums import TenantEntityState
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.charge_codes.schemas.list_tenant_charge_codes import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantChargeCodesRequestDto,
    ListTenantChargeCodesResponseDto, ListTenantChargeCodeWithServices,
)

from app.services.tenant.schemas.list_tenant_entities import AllowedFilterFields as TenantEntityAllowedFilterFields
from app.services.tenant.commands.list_tenant_entities import ListTenantEntities
from app.services.tenant.schemas.list_tenant_entities import ListTenantEntitiesRequestDto


class ListTenantChargeCodes(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantChargeCodesRequestDto, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.tenant_charge_code_repo = TenantChargeCodeRepository(db_session=db_session)

    async def execute(self) -> ListTenantChargeCodesResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantChargeCode).options(
            selectinload(TenantChargeCode.services),
            selectinload(TenantChargeCode.created_by),
            with_loader_criteria(
                TenantChargeCodeService,
                TenantChargeCodeService.state == TenantChargeCodeServiceState.ACTIVE.value
            )
        )

        query = self.tenant_charge_code_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_charge_code_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_charge_code_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        if sort_by or sort_order:
            query = self.tenant_charge_code_repo.apply_sorting(query, sort_by, sort_order)

        tenant_charge_codes = await self.tenant_charge_code_repo.execute_query(query=query)

        data = [ListTenantChargeCodeWithServices.model_validate(charge_code) for charge_code in tenant_charge_codes]

        if self.request_dto.filters.utility_charge_code_id and not (
                self.request_dto.sort_by or self.request_dto.sort_order):
            data = self._reorder_by_typesense(data=data, utility_id=self.request_dto.filters.utility_charge_code_id)
        typesense_pages = self.request_dto.typesense_pagination or []
        total_pages = 0
        if typesense_pages:
            total_count = typesense_pages.total_count
            page = typesense_pages.page
            page_limit = typesense_pages.page_limit
            total_pages = typesense_pages.total_pages

        await self.set_additional_data(data)

        return ListTenantChargeCodesResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=total_pages or (total_count + page_limit - 1) // page_limit,
        )

    @staticmethod
    def _reorder_by_typesense(data: list, utility_id: list) -> list:
        if not data or not utility_id:
            return data
        if not isinstance(utility_id, list):
            utility_id = [utility_id]
        id_index_map = {str(id_): index for index, id_ in enumerate(utility_id)}
        return sorted(data, key=lambda x: id_index_map.get(str(x.utility_charge_code_id), float('inf')))

    async def set_additional_data(self, data) -> None:
        entity_data = None
        if self.request_dto.entity_data_required:
            entity_ids = {eid for item in data if item.tenant_entity_ids for eid in item.tenant_entity_ids}

            if entity_ids:
                dto = ListTenantEntitiesRequestDto(page_limit=MaxPageLimit.MEDIUM, pagination_data_required=False)

                filters = TenantEntityAllowedFilterFields(id=list(entity_ids), state=TenantEntityState.ACTIVE)

                dto.filters = filters
                entity_results = await ListTenantEntities(request_dto=dto, db_session=self.db_session).execute()
                entity_data = { data['id']: data  for data in entity_results.data}

        for record in data:
            if self.request_dto.entity_data_required and entity_data:
                record.tenant_entities = [
                    entity_data[entity_id]
                    for entity_id in (record.tenant_entity_ids or [])
                    if entity_id in entity_data
                ]