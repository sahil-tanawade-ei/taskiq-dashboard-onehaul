from sqlalchemy import Column, String
from sqlalchemy.orm import relationship

from app.constants.enums.tenant_enums import TenantState
from app.extensions.base_model_mixin import BaseModelMixin


class TenantUser(BaseModelMixin):
    __tablename__ = 'tenant_users'

    tenant_id = Column(String(50), nullable=False)
    user_id = Column(String(50), nullable=False)
    oh_tenant_user_id = Column(String(50), unique=True, nullable=True)
    allowed_login_methods = Column(String(50), nullable=True)
    state = Column(String(50), default=TenantState.ACTIVE.value, nullable=False, index=True)

    tenant = relationship('TenantUser', back_populates='tenant_users')

    def __repr__(self):
        return (f"<TenantUser(id={self.id}, tenant_id={self.tenant_id}, user_id={self.user_id}, "
                f"oh_tenant_user_id={self.oh_tenant_user_id}, allowed_login_methods={self.allowed_login_methods})>")
