from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant import Tenant
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.models.tenant_entity_user import TenantEntityUser
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.schemas.tenant_schema import (
    TenantCreate,
    TenantEntityCreate,
    TenantEntityUserCreate,
    TenantRead,
    TenantUpdate,
)
from app.services.tenant.schemas.tenant_user_schema import TenantUserCreate


class TenantRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=Tenant)
        self.db_session = db_session

    async def create_tenant(self, data: TenantCreate) -> TenantRead:
        tenant = Tenant(**data.to_dict())

        try:
            self.db_session.add(tenant)
            await self.db_session.flush()
            return tenant
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating tenant: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant creation: {e!s}") from e

    async def create_tenant_user(self, tenant: Tenant, data: TenantUserCreate) -> TenantUser:
        try:
            stmt = select(TenantUser).where(
                TenantUser.tenant_id == tenant.id,
                TenantUser.user_id == data.user_id
            )
            result = await self.db_session.execute(stmt)
            tenant_user = result.scalars().first()

            update_data = data.to_dict()

            if tenant_user:
                for key, value in update_data.items():
                    setattr(tenant_user, key, value)
            else:
                update_data["tenant_id"] = tenant.id
                tenant_user = TenantUser(**update_data)
                self.db_session.add(tenant_user)

            await self.db_session.flush()
            return tenant_user

        except SQLAlchemyError as e:
            await self.db_session.rollback()
            raise AppDatabaseError(f"Database error occurred while creating tenant user: {e}") from e

        except Exception as e:
            await self.db_session.rollback()
            raise AppDatabaseError(f"Unexpected error during tenant user creation: {e}") from e

    async def create_tenant_entity(self, tenant: Tenant, data: TenantEntityCreate) -> TenantEntity:
        try:
            tenant_entity = TenantEntity(**data.to_dict(), tenant_id=tenant.id)
            self.db_session.add(tenant_entity)
            await self.db_session.flush()
            return tenant_entity

        except SQLAlchemyError as e:
            await self.db_session.rollback()
            raise AppDatabaseError(f"Database error occurred while creating tenant entity: {e}") from e
        except Exception as e:
            await self.db_session.rollback()
            raise AppDatabaseError(f"Unexpected error during tenant entity creation: {e}") from e

    async def create_tenant_entity_user(self, data: TenantEntityUserCreate) -> TenantEntityUser:
        try:
            tenant_entity_user = TenantEntityUser(**data.to_dict())
            self.db_session.add(tenant_entity_user)
            await self.db_session.flush()

            return tenant_entity_user
        except SQLAlchemyError as e:
            await self.db_session.rollback()
            raise AppDatabaseError(f"Database error occurred while creating tenant entity user: {e}") from e
        except Exception as e:
            await self.db_session.rollback()
            raise AppDatabaseError(f"Unexpected error during tenant entity user creation: {e}") from e

    async def find_by_subdomain(self, subdomain: str) -> Tenant | None:
        try:
            stmt = select(Tenant).where(Tenant.subdomain == subdomain)
            result = await self.db_session.execute(stmt)
            return result.scalars().first()
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while finding tenant by subdomain: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant lookup: {e!s}") from e

    async def update_tenant(self, dto: TenantUpdate) -> TenantRead:
        tenant_id = dto.id

        tenant = await self.find_by_id(tenant_id)
        breakpoint()
        if not tenant:
            raise Exception(f"tenant with id {tenant_id} not found")

        try:
            tenant = await self.update(tenant, **dto.to_dict())

            return TenantRead.model_validate(tenant)
        except Exception as e:
            raise Exception(f"Error while updating the tenant: {e!s}")
