import math
from sqlalchemy import func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.commands.get_tenant_preference_details import GetTenantPreferenceDetails
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.get_tenant_preference_details import GetTenantPreferenceDetailsRequest
from app.services.tenant.schemas.list_tenant_totp_users_schema import ListTenantTotpUsersResponse, ListTenantTotpUsersRequest
from app.services.tenant.schemas.tenant_user_schema import TenantUserReadSummaryWithUser
from app.services.users.models.user import User


class ListTenantTotpUsers(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantTotpUsersRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)

    async def execute(self) -> ListTenantTotpUsersResponse:
        page = self.request_dto.page
        page_limit = self.request_dto.page_limit
        offset = (page - 1) * page_limit

        tenant_id = self.request_dto.filters.tenant_id if self.request_dto.filters else None

        preference_request = GetTenantPreferenceDetailsRequest(tenant_id=tenant_id)
        preference_command = GetTenantPreferenceDetails(
            request_dto=preference_request,
            db_session=self.db_session
        )
        preference_details = await preference_command.execute()

        mandatory_totp_user_ids = preference_details.mandatory_totp_tenant_user_ids or []
        excluded_totp_user_ids = preference_details.excluded_totp_tenant_user_ids or []

        base_query = (
            select(TenantUser)
            .options(selectinload(TenantUser.user), selectinload(TenantUser.employment_entity))
            .join(TenantUser.user)
            .where(TenantUser.tenant_id == tenant_id)
        )

        mandatory_filter = self.request_dto.filters.mandatory_totp_tenant_user_ids if self.request_dto.filters else None
        excluded_filter = self.request_dto.filters.excluded_totp_tenant_user_ids if self.request_dto.filters else None

        if mandatory_filter is True and excluded_filter is not True:
            if mandatory_totp_user_ids:
                base_query = base_query.where(TenantUser.id.in_(mandatory_totp_user_ids))
        elif excluded_filter is True and mandatory_filter is not True:
            if excluded_totp_user_ids:
                base_query = base_query.where(TenantUser.id.in_(excluded_totp_user_ids))
        elif mandatory_filter is True and excluded_filter is True:
            all_user_ids = list(set(mandatory_totp_user_ids + excluded_totp_user_ids))
            if all_user_ids:
                base_query = base_query.where(TenantUser.id.in_(all_user_ids))

        if self.request_dto.filters and self.request_dto.filters.search_query:
            search_term = f"%{self.request_dto.filters.search_query}%"
            base_query = base_query.where(
                or_(
                    User.name.ilike(search_term),
                    User.email.ilike(search_term)
                )
            )

        count_query = base_query.with_only_columns(func.count(TenantUser.id))
        count_result = await self.db_session.execute(count_query)
        total_count = count_result.scalar_one()

        ordered_query = base_query.order_by(User.name.asc())

        paginated_query = ordered_query.offset(offset).limit(page_limit)

        result = await self.db_session.execute(paginated_query)
        tenant_users = result.scalars().all()

        tenant_user_list = []
        for tenant_user in tenant_users:
            tenant_user_summary = TenantUserReadSummaryWithUser.model_validate(tenant_user)

            tenant_user_summary.mandatory_totp_user = tenant_user.id in mandatory_totp_user_ids
            tenant_user_summary.excluded_totp_user = tenant_user.id in excluded_totp_user_ids

            tenant_user_list.append(tenant_user_summary)

        total_pages = math.ceil(total_count / page_limit) if total_count > 0 else 0

        return ListTenantTotpUsersResponse(
            data=tenant_user_list,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=total_pages
        )
