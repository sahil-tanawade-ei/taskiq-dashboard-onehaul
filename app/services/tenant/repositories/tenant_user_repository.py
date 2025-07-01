from sqlalchemy.sql import Select
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.schemas.tenant_user_schema import TenantUserCreate
from app.services.users.models.user import User


class TenantUserRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantUser)

    async def create_tenant_user(self, payload: TenantUserCreate) -> TenantUser:
        tenant_user_data = payload.model_dump()
        tenant_user_data["state"] = "active"
        tenant_user = TenantUser(**tenant_user_data)

        try:
            self.db_session.add(tenant_user)
            await self.db_session.flush()
            return tenant_user
        except Exception as e:
            raise RuntimeError(f"Error creating tenant user: {e!s}") from e

    @staticmethod
    def apply_email_filter(query: Select, email: str) -> Select:
        return query.join(TenantUser.user).where(User.email.ilike(f"%{email}%"))
