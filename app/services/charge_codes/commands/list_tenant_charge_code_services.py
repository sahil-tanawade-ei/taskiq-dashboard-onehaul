from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.repositories.tenant_charge_code_service_repository import (
    TenantChargeCodeServiceRepository,
)
from app.services.charge_codes.schemas.list_tenant_charge_code_services import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantChargeCodeServicesRequest,
    ListTenantChargeCodeServicesResponse,
)
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceWithChargeRead,
)


class ListTenantChargeCodeServices(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantChargeCodeServicesRequest, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.charge_code_service_repo = TenantChargeCodeServiceRepository(db_session=db_session)

    async def execute(self) -> ListTenantChargeCodeServicesResponse:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantChargeCodeService).options(
            selectinload(TenantChargeCodeService.tenant_charge_code)
        )
        query = self.charge_code_service_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.charge_code_service_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.charge_code_service_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)
        if sort_by or sort_order:
            query = self.charge_code_service_repo.apply_sorting(query, sort_by, sort_order)

        tenant_charge_code_services = await self.charge_code_service_repo.execute_query(query=query)
        data = [
                TenantChargeCodeServiceWithChargeRead.model_validate(code_services) for code_services in
                tenant_charge_code_services
            ]
        if self.request_dto.filters.utility_charge_code_service_id and not (self.request_dto.sort_by or self.request_dto.sort_order):
            data=self._reorder_by_typesense(data=data, utility_id=self.request_dto.filters.utility_charge_code_service_id)
        
        typesense_pages = self.request_dto.typesense_pagination or []
        total_pages = 0
        if typesense_pages:
            total_count = typesense_pages.total_count
            page = typesense_pages.page
            page_limit = typesense_pages.page_limit
            total_pages = typesense_pages.total_pages
        
        return ListTenantChargeCodeServicesResponse(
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
        return sorted(data, key=lambda x: id_index_map.get(str(x.utility_charge_code_service_id), float('inf')))   


