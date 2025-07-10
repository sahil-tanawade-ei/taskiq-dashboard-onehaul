from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.list_users import (
    DirectFilterFields,
    IndirectFilterFields,
    ListUsersRequestDto,
    ListUsersResponseDto,
)


class ListUsers(BaseCommand):
    def __init__(self, request_dto: ListUsersRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.user_repo = UserRepository(self.db_session)

    async def execute(self) -> ListUsersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        query = select(User)

        query = self.user_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )
        query = self.user_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.user_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        users = await self.user_repo.execute_query(query=query)

        return ListUsersResponseDto(
            data=self._serialize_users(users),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )

    @staticmethod
    def _serialize_users(users) -> list[dict[str, Any]]:
        return [
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
                "updated_at": user.updated_at.isoformat(),
            }
            for user in users
        ]