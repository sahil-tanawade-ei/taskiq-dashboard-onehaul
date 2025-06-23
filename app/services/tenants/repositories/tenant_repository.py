from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppError, DatabaseError, ErrorType
from app.services.tenants.models.tenant import Tenant
from app.services.tenants.models.tenant_user import TenantUser
from app.services.tenants.schemas.tenant_schema import TenantCreate
from app.services.tenants.tenant_constants import TENANT_ACTIVE_STATE, TENANT_USER_ACTIVE_STATE


class TenantRepository:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def create_tenant(self, data: TenantCreate) -> Tenant:
        tenant = Tenant(**data.model_dump())

        try:
            self.db_session.add(tenant)
            await self.db_session.flush()
            return tenant
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while creating tenant: {e!s}") from e
        except Exception as e:
            raise RuntimeError(f"Unexpected error during tenant creation: {e!s}") from e

    async def get_all_tenants_by_user(self, user_id: int) -> list[dict]:
        try:
            stmt = select(Tenant, TenantUser).join(
                TenantUser, Tenant.id == TenantUser.tenant_id
            ).where(
                TenantUser.user_id == user_id,
                Tenant.state == TENANT_ACTIVE_STATE,
                TenantUser.state == TENANT_USER_ACTIVE_STATE
            )

            result = await self.db_session.execute(stmt)

            tenant_list = []

            for tenant, tenant_user in result.all():
                tenant_data = tenant.to_dict()
                tenant_data["website_url"] = tenant.website_url()
                tenant_data['tenant_user'] = tenant_user.to_dict()
                tenant_list.append(tenant_data)

            return tenant_list

        except SQLAlchemyError as e:
            raise DatabaseError(
                f"Failed to fetch tenants for user {user_id}",
                details={"error": str(e)}
            ) from e
        except Exception as e:
            raise AppError(
                message="Unexpected error during tenant retrieval",
                error_type=ErrorType.INTERNAL_ERROR,
                details={"error": str(e)}
            ) from e
