from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppBusinessLogicError, AppNotFoundError, AppSerializationError
from app.extensions.base_command import BaseCommand
from app.services.tenant.helpers.tenant_helper import TenantHelper
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.get_tenant_user import GetTenantUserRequestDto


class GetTenantUser(BaseCommand):
    def __init__(self, request_dto: GetTenantUserRequestDto, db_session: AsyncSession):
        self.db_session = db_session
        self.request_dto = request_dto
        self.tenant_user_repo = TenantUserRepository(self.db_session)

    async def execute(self):
        try:
            query = select(TenantUser).options(
                selectinload(TenantUser.user),
                selectinload(TenantUser.employment_entity),
                selectinload(TenantUser.reporting_manager),
                selectinload(TenantUser.exclusive_entity)
            )

            query = query.where(TenantUser.id == self.request_dto.tenant_user_id)

            tenant_users = await self.tenant_user_repo.execute_query(query=query)

            if len(tenant_users) == 0:
                raise AppNotFoundError(f"Tenant user with ID {self.request_dto.tenant_user_id} not found.")
            else:
                try:
                    return TenantHelper.serialize_tenant_user(tenant_users[0])
                except Exception as e:
                    raise AppSerializationError(f"Failed to serialize tenant user: {e}") from e
        except AppNotFoundError:
            raise
        except Exception as e:
            raise AppBusinessLogicError(f"Unexpected error: {e}") from e
