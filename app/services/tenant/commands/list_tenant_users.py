from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_command import BaseCommand
from app.services.tenant.helpers.tenant_helper import TenantHelper
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.list_tenant_users import (
    AllowedFilterFields,
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantUsersRequestDto,
    ListTenantUsersResponseDto,
)


class ListTenantUsers(BaseCommand):
    def __init__(self, request: Request, request_dto: ListTenantUsersRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.request = request
        self.tenant_user_repo = TenantUserRepository(self.db_session)

    async def execute(self) -> ListTenantUsersResponseDto:
        platform_mode = self.request.state.platform_mode
        current_entity_id = self.request.state.current_tenant_entity_id

        if self.request_dto.filters is None:
            self.request_dto.filters = AllowedFilterFields()

        if platform_mode == PlatformModes.LOGISTICS.value and current_entity_id:
            self.request_dto.filters.tenant_entity_id = current_entity_id

        filters = self.request_dto.filters
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantUser).options(
            selectinload(TenantUser.user),
            selectinload(TenantUser.employment_entity),
            selectinload(TenantUser.reporting_manager),
            selectinload(TenantUser.exclusive_entity)
        )

        query = self.tenant_user_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_user_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_user_repo.find_total_count_by_query(query=query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.tenant_user_repo.apply_sorting(query, sort_by, sort_order)

        tenant_users = await self.tenant_user_repo.execute_query(query=query)

        return ListTenantUsersResponseDto(
            data=TenantHelper.serialize_tenant_users(tenant_users),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )
