from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.tenants.models.tenant_user import TenantUser
from app.services.tenants.schemas.tenant_user_schema import TenantUserCreate
from app.services.users.models.user import User


class TenantUserRepository:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def create_tenant_user(self, data: TenantUserCreate) -> TenantUser:
        try:
            tenant_user = TenantUser(**data.model_dump())
            self.db_session.add(tenant_user)
            await self.db_session.flush()
            return tenant_user
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while creating tenant user: {e!s}") from e
        except Exception as e:
            raise RuntimeError(f"Unexpected error during tenant user creation: {e!s}") from e

    async def get_tenant_user_by_email(self, email: str) -> TenantUser | None:
        try:
            query = select(TenantUser).join(User).where(User.email == email)
            result = await self.db_session.execute(query)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while fetching tenant user by email: {e!s}") from e
        except Exception as e:
            raise RuntimeError(f"Unexpected error during fetching tenant user by email: {e!s}") from e
