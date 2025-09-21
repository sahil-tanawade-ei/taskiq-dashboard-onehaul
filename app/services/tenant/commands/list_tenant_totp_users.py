from sqlalchemy import case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.models.tenant_user_auth_settings import TenantUserAuthSetting
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.list_tenant_totp_users_schema import (
    DirectFilterFields,
    ListTenantTotpUsersRequest,
    ListTenantTotpUsersResponse,
)
from app.services.users.models.user import User


class ListTenantTotpUsers(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantTotpUsersRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)

    async def execute(self) -> ListTenantTotpUsersResponse:

        query = (
            select(TenantUser)
            .options(
                selectinload(TenantUser.user),
                selectinload(TenantUser.employment_entity),
                selectinload(TenantUser.auth_settings)
            )
            .join(TenantUser.user)
            .outerjoin(TenantUser.employment_entity)
            .join(TenantUser.auth_settings)
        )

        if self.request_dto.filters:
            # Apply direct filters using repository
            query = self.tenant_user_repo.apply_direct_filter(
                query=query,
                filters=self.request_dto.filters,
                allowed_fields=DirectFilterFields.model_fields.keys()
            )

            # Custom search query filter
            if self.request_dto.filters.search_query:
                search_term = f"%{self.request_dto.filters.search_query}%"
                query = query.where(
                    or_(
                        User.name.ilike(search_term),
                        User.email.ilike(search_term),
                        TenantEntity.legal_name.ilike(search_term)
                    )
                )

        total_count = await self.tenant_user_repo.find_total_count_by_query(query=query)

        if (self.request_dto.filters and
                self.request_dto.filters.is_totp_mandatory is True):

            totp_priority = case(
                (TenantUserAuthSetting.is_totp_mandatory == True, 1),
                else_=2
            )
            query = query.order_by(totp_priority.asc())
        elif (self.request_dto.filters and
              self.request_dto.filters.is_totp_exempted is True):

            totp_exempted_priority = case(
                (TenantUserAuthSetting.is_totp_exempted == True, 1),
                else_=2
            )
            query = query.order_by(totp_exempted_priority.asc())
        else:
            query = self.tenant_user_repo.apply_sorting(
                query,
                self.request_dto.sort_by,
                self.request_dto.sort_order
            )

        query = query.offset((self.request_dto.page - 1) * self.request_dto.page_limit).limit(
            self.request_dto.page_limit)

        tenant_users = await self.tenant_user_repo.execute_query(query=query)

        processed_users = []
        for tenant_user in tenant_users:
            user_data = tenant_user.__dict__.copy()

            user_data['is_totp_mandatory'] = None
            user_data['is_totp_exempted'] = None

            if hasattr(tenant_user, 'auth_settings') and tenant_user.auth_settings:
                for auth_setting in tenant_user.auth_settings:
                    if auth_setting.is_totp_mandatory is not None:
                        user_data['is_totp_mandatory'] = auth_setting.is_totp_mandatory
                    if auth_setting.is_totp_exempted is not None:
                        user_data['is_totp_exempted'] = auth_setting.is_totp_exempted
                    break

            processed_users.append(user_data)

        total_pages = ((total_count + self.request_dto.page_limit - 1) // self.request_dto.page_limit)

        return ListTenantTotpUsersResponse(
            data=processed_users,
            total_count=total_count,
            total_pages=total_pages,
            page=self.request_dto.page,
            page_limit=self.request_dto.page_limit
        )
