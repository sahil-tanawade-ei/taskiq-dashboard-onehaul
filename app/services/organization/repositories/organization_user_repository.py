
from sqlalchemy import Select, or_
from sqlalchemy.ext.asyncio import AsyncSession


from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_user import OrganizationUser


class OrganizationUserRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=OrganizationUser)
        self.db_session = db_session

