from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import OrganizationUserCreate, OrganizationUserRead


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
