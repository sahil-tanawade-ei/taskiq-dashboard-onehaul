from sqlalchemy.ext.asyncio import AsyncSession

from app.core.base_hooks import BaseHooks
from app.core.error_handler import AppValidationError
from app.core.hook_decorators import before_flush
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository


class TenantUserHooks(BaseHooks):
    def __init__(self, db_session: AsyncSession):
        super().__init__(model=TenantUser, db_session=db_session)
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)

    @before_flush
    async def validate_exclusive_entity(self, instance: TenantUser):
        if instance.is_exclusive and not instance.exclusive_entity_id:
            raise AppValidationError(details={
                "exclusive_entity_id": "must be set when is_exclusive is True"}
            )

        if not instance.is_exclusive and instance.exclusive_entity_id:
            instance.exclusive_entity_id = None

        if instance.is_exclusive and instance.exclusive_entity_id:
            exclusive_entity = await self.tenant_entity_repo.find_by_id(instance.exclusive_entity_id)
            if not exclusive_entity or (exclusive_entity and not exclusive_entity.state == 'active'):
                raise AppValidationError(
                    details={"exclusive_entity_id": "Entity does not exist or inactive"}
                )
