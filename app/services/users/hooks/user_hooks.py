from sqlalchemy.ext.asyncio import AsyncSession

from app.core.base_hooks import BaseHooks
from app.core.hook_decorators import before_validation
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.users.models.user import User


class UserHooks(BaseHooks):
    def __init__(self, user: User, db_session: AsyncSession):
        super().__init__(model=user, db_session=db_session)
        self.user = user
        self.tenant_location_repo = TenantLocationRepository(db_session=db_session)

    @before_validation
    async def validation_country_id(self):
        await self.tenant_location_repo.find_by('id', 1)
