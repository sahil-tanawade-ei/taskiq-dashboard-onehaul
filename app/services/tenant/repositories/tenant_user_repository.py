from sqlalchemy.sql import Select
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user import TenantUser
from app.services.users.models.user import User


class TenantUserRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantUser)

    @staticmethod
    def apply_email_filter(query: Select, email: str) -> Select:
        return query.join(TenantUser.user).where(User.email.ilike(f"%{email}%"))
