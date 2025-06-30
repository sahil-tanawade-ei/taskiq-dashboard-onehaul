from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from app.constants.enums.tenant_enums import TenantState
from app.extensions.base_model_mixin import BaseModelMixin


class TenantUser(BaseModelMixin):
    __tablename__ = 'tenant_users'

    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    oh_tenant_user_id = Column(Integer, unique=True, nullable=True)
    allowed_login_methods = Column(ARRAY(String), nullable=True, default=[])
    state = Column(String(50), default=TenantState.ACTIVE.value, nullable=False, index=True)

    tenant = relationship('Tenant', back_populates='tenant_users')

    def __repr__(self):
        return (f"<TenantUser(id={self.id}, tenant_id={self.tenant_id}, user_id={self.user_id}, "
                f"oh_tenant_user_id={self.oh_tenant_user_id}, allowed_login_methods={self.allowed_login_methods})>")
