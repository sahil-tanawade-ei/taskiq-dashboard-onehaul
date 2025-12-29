from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.selectable import Select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import (
    OrganizationUserCreate,
    OrganizationUserRead,
)
from app.services.users.models.user import User
from sqlalchemy.future import select
from app.constants.enums.organization_enums import OrganizationUserState


class OrganizationUserRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=OrganizationUser)
        self.db_session = db_session

    async def create_organization_user(self, dto: OrganizationUserCreate) -> OrganizationUserRead:
        try:
            organization_user = OrganizationUser(**dto.to_dict())
            organization_user = await self.add_and_flush(instance=organization_user)
            return OrganizationUserRead.model_validate(organization_user.to_dict())
        except SQLAlchemyError as e:
            raise AppDatabaseError("Failed to create organization user", details={"error": str(e)})

    async def get_organization_user_by_id(self, id: int) -> OrganizationUserRead | None:
        query = select(OrganizationUser).where(OrganizationUser.id == id)
        result = await self.db_session.execute(query)
        organization_user = result.scalar_one_or_none()
        if organization_user is None:
            return None
        return OrganizationUserRead.model_validate(organization_user)

    async def update_organization_user(self, organization_user: OrganizationUser, work_scope: str | None = None, tags: list[str] | None = None) -> OrganizationUserRead:
        try:
            if work_scope is not None:
                organization_user.work_scope = work_scope
            if tags is not None:
                organization_user.tags = tags
            await self.update_and_flush(organization_user)
            return OrganizationUserRead.model_validate(organization_user)
        except SQLAlchemyError as e:
            raise AppDatabaseError("Failed to update organization user", details={"error": str(e)}) from e

    async def mark_as_inactive(self, organization_user: OrganizationUser) -> OrganizationUserRead:
        try:
            organization_user.state = OrganizationUserState.INACTIVE.value
            await self.update_and_flush(organization_user)
            return OrganizationUserRead.model_validate(organization_user)
        except SQLAlchemyError as e:
            raise AppDatabaseError("Failed to deactivate organization user", details={"error": str(e)}) from e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_term = f"%{search_query}%"
        query = query.join(OrganizationUser.user)

        return query.where(
            or_(
                User.name.ilike(search_term),
                User.email.ilike(search_term)
            )
        )
