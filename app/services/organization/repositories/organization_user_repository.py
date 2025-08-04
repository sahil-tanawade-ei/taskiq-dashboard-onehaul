from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.selectable import Select
from sqlalchemy import or_
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import OrganizationUserCreate, OrganizationUserRead
from sqlalchemy.orm import aliased
from app.services.users.models.user import User

class OrganizationUserRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=OrganizationUser)
        self.db_session = db_session

    async def create_organization_user(self, dto: OrganizationUserCreate) -> OrganizationUserRead:
        try:
            organization_user = OrganizationUser(**dto.to_dict())
            organization_user = await self.add_and_flush(instance=organization_user)
            return OrganizationUserRead.model_validate(organization_user)
        except SQLAlchemyError as e:
            raise AppDatabaseError("Failed to create organization user", details={"error": str(e)})

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_term = f"%{search_query}%"

        # Ensure the join to User is in place
        query = query.join(User, OrganizationUser.user_id == User.id)

        return query.where(
            or_(
                User.name.ilike(search_term),
                User.email.ilike(search_term)
            )
        )