from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.auth.helper.auth_helper import max_session_limit_reached
from app.services.users.models.user_session import UserSession
from app.services.users.repositories.user_session_repository import UserSessionRepository
from app.services.users.schemas.list_user_session_details import (
    DirectFilterFields,
    IndirectFilterFields,
    ListUserSessionDetailsRequest,
    ListUserSessionDetailsResponse,
    ListUserSessionDetailsSummary,
)


class ListUserSessionDetails(AsyncBaseCommand):
    def __init__(self, request_dto: ListUserSessionDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.repo = UserSessionRepository(db_session=db_session)

    async def execute(self) -> ListUserSessionDetailsResponse:

        if not self.request_dto.filters.user_id:
            raise ValueError("user_id is required")

        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = (
            select(UserSession).where(UserSession.user_id == self.request_dto.filters.user_id)
        )

        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

        total_count = await self.repo.find_total_count_by_query(query)

        query = self.repo.apply_sorting(query, sort_by, sort_order)
        query = query.offset((page - 1) * page_limit).limit(page_limit)

        sessions = await self.repo.execute_query(query)

        sessions_response = await self.get_sessions_response(sessions)

        is_max_session_limit_reached = max_session_limit_reached(total_count)

        return ListUserSessionDetailsResponse(
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            data=sessions_response,
            total_pages=(total_count + page_limit - 1) // page_limit,
            is_max_session_limit_reached=is_max_session_limit_reached
        )

    async def get_sessions_response(self, sessions):
        details = []
        for session in sessions:
            summary = ListUserSessionDetailsSummary.model_validate(session)
            summary.is_current_session = (session.id == self.request_dto.current_session_id)
            details.append(summary)
        return details
