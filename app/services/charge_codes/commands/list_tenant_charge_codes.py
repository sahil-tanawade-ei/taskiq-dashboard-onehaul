from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.charge_codes.schemas.list_tenant_charge_codes import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantChargeCodesRequestDto,
    ListTenantChargeCodesResponseDto,
)
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead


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
            selectinload(TenantChargeCode.services)  # Adjust attribute name as per your model
        )

        query = self.tenant_charge_code_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_charge_code_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_charge_code_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.tenant_charge_code_repo.apply_sorting(query, sort_by, sort_order)

        tenant_charge_codes = await self.tenant_charge_code_repo.execute_query(query=query)

        return ListTenantChargeCodesResponseDto(
            data=[
                TenantChargeCodeRead.model_validate({
                    **charge_code.__dict__,
                    "services": charge_code.services
                }) for charge_code in tenant_charge_codes
            ],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
