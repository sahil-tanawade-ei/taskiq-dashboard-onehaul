from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.operators.models.tenant_operator import TenantOperator
from app.services.operators.repositories.tenant_operator_repository import TenantOperatorRepository
from app.services.operators.schemas.list_tenant_operators import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantOperatorsRequestDto,
    ListTenantOperatorsResponseDto,
)
from app.services.operators.schemas.tenant_operator import TenantOperatorRead


class ListTenantOperators(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantOperatorsRequestDto, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.tenant_operator_repo = TenantOperatorRepository(db_session=db_session)

    async def execute(self) -> ListTenantOperatorsResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantOperator)

        query = self.tenant_operator_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_operator_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_operator_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.tenant_operator_repo.apply_sorting(query, sort_by, sort_order)

        tenant_operators = await self.tenant_operator_repo.execute_query(query=query)

        return ListTenantOperatorsResponseDto(
            data=[TenantOperatorRead.model_validate(operator) for operator in tenant_operators],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
