from sqlalchemy import or_, func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.selectable import Select

from app.constants.enums.organization_enums import OrganizationUserState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import (
    OrganizationUserCreate,
    OrganizationUserRead,
)
from app.services.users.models.user import User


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
    
    async def update_organization_user(self, organization_user: OrganizationUser, **kwargs) -> OrganizationUserRead:
        try:
            for key, value in kwargs.items():
                if hasattr(organization_user, key):
                    setattr(organization_user, key, value)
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

    async def mark_as_active(self, organization_user: OrganizationUser) -> OrganizationUserRead:
        try:
            organization_user.state = OrganizationUserState.ACTIVE.value
            await self.update_and_flush(organization_user)
            return OrganizationUserRead.model_validate(organization_user)
        except SQLAlchemyError as e:
            raise AppDatabaseError("Failed to activate organization user", details={"error": str(e)}) from e

    async def get_organization_users_count(self, organization_persona_id: int) -> int:
        query = select(func.count(OrganizationUser.id)).where(OrganizationUser.organization_persona_id == organization_persona_id).where(OrganizationUser.state == OrganizationUserState.ACTIVE.value)
        result = await self.db_session.execute(query)
        return result.scalar_one() or 0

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
