from sqlalchemy import select, case, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.models.tenant_user_auth_settings import TenantUserAuthSetting
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.list_tenant_totp_users_schema import (
    ListTenantTotpUsersResponse,
    ListTenantTotpUsersRequest,
    DirectFilterFields
)
from app.services.users.models.user import User
from app.services.tenant.models.tenant_entity import TenantEntity


class ListTenantTotpUsers(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantTotpUsersRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)

    async def execute(self) -> ListTenantTotpUsersResponse:
        query = self._build_base_query()
        query = self._apply_filters(query)

        total_count = await self.tenant_user_repo.find_total_count_by_query(query=query)

        query = self._apply_sorting(query)
        query = self._apply_pagination(query)

        tenant_users = await self.tenant_user_repo.execute_query(query=query)
        processed_users = self._process_users_data(tenant_users)

        total_pages = self._calculate_total_pages(total_count)

        return ListTenantTotpUsersResponse(
            data=processed_users,
            total_count=total_count,
            total_pages=total_pages,
            page=self.request_dto.page,
            page_limit=self.request_dto.page_limit
        )

    def _build_base_query(self):
        return (
            select(TenantUser)
            .options(
                selectinload(TenantUser.user),
                selectinload(TenantUser.employment_entity),
                selectinload(TenantUser.auth_settings)
            )
            .join(TenantUser.user)
            .outerjoin(TenantUser.employment_entity)
            .outerjoin(TenantUser.auth_settings)  # Changed from join to outerjoin
        )

    def _apply_filters(self, query):
        if not self.request_dto.filters:
            return query

        query = self.tenant_user_repo.apply_direct_filter(
            query=query,
            filters=self.request_dto.filters,
            allowed_fields=DirectFilterFields.model_fields.keys()
        )

        if self.request_dto.filters.search_query:
            query = self._apply_search_filter(query)

        return query

    def _apply_search_filter(self, query):
        search_term = f"%{self.request_dto.filters.search_query}%"
        return query.where(
            or_(
                User.name.ilike(search_term),
                User.email.ilike(search_term),
                TenantEntity.legal_name.ilike(search_term)
            )
        )

    def _apply_sorting(self, query):
        if not self.request_dto.filters:
            return self._apply_default_sorting(query)

        if hasattr(self.request_dto.filters, 'is_totp_mandatory') and self.request_dto.filters.is_totp_mandatory is not None:
            return self._apply_totp_mandatory_sorting(query)

        elif hasattr(self.request_dto.filters, 'is_totp_exempted') and self.request_dto.filters.is_totp_exempted is not None:
            return self._apply_totp_exempted_sorting(query)

        else:
            return self._apply_default_sorting(query)

    def _apply_totp_mandatory_sorting(self, query):
        totp_priority = case(
            (TenantUserAuthSetting.is_totp_mandatory == True, 1),
            else_=2
        )
        return query.order_by(totp_priority.asc())

    def _apply_totp_exempted_sorting(self, query):
        totp_exempted_priority = case(
            (TenantUserAuthSetting.is_totp_exempted == True, 1),
            else_=2
        )
        return query.order_by(totp_exempted_priority.asc())

    def _apply_default_sorting(self, query):
        return self.tenant_user_repo.apply_sorting(
            query,
            self.request_dto.sort_by,
            self.request_dto.sort_order
        )

    def _apply_pagination(self, query):
        offset = (self.request_dto.page - 1) * self.request_dto.page_limit
        return query.offset(offset).limit(self.request_dto.page_limit)

    def _process_users_data(self, tenant_users) -> list:
        processed_users = []

        for tenant_user in tenant_users:
            user_data = self._extract_user_base_data(tenant_user)
            user_data = self._extract_totp_settings(tenant_user, user_data)
            processed_users.append(user_data)

        return processed_users

    def _extract_user_base_data(self, tenant_user) -> dict:
        user_data = tenant_user.__dict__.copy()
        user_data['is_totp_mandatory'] = None
        user_data['is_totp_exempted'] = None
        return user_data

    def _extract_totp_settings(self, tenant_user, user_data: dict) -> dict:
        if hasattr(tenant_user, 'auth_settings') and tenant_user.auth_settings:
            for auth_setting in tenant_user.auth_settings:
                if auth_setting.is_totp_mandatory is not None:
                    user_data['is_totp_mandatory'] = auth_setting.is_totp_mandatory
                if auth_setting.is_totp_exempted is not None:
                    user_data['is_totp_exempted'] = auth_setting.is_totp_exempted
                break  # Take the first auth setting

        return user_data

    def _calculate_total_pages(self, total_count: int) -> int:
        return (total_count + self.request_dto.page_limit - 1) // self.request_dto.page_limit
