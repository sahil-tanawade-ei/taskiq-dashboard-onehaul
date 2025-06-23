from sqlalchemy import ARRAY, Column, ForeignKey, Index, Integer, String
from sqlalchemy.orm import relationship, validates

from app.extensions.base_model_mixin import BaseModelMixin
from app.services.tenants.tenant_constants import (
    TENANT_USER_ACTIVE_STATE,
    TENANT_USER_ALLOWED_LOGIN_METHODS,
    TENANT_USER_VALID_STATES,
)


class TenantUser(BaseModelMixin):
    __tablename__ = 'tenant_users'

    tenant_id = Column(Integer, ForeignKey('tenants.id'), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    allowed_login_methods = Column(ARRAY(String), nullable=True, default=[])
    state = Column(String(50), default=TENANT_USER_ACTIVE_STATE, nullable=False, index=True)

    tenant = relationship('Tenant', back_populates='tenant_users')
    user = relationship('User')

    __table_args__ = (
        Index('ix_tenant_user_tenant_id_user_id_state', 'tenant_id', 'user_id', 'state'),
        Index('uq_tenant_user_tenant_id_user_id', 'tenant_id', 'user_id', unique=True)
    )

    def __repr__(self):
        return (f"<TenantUser(id={self.id}, tenant_id={self.tenant_id}, user_id={self.user_id}, "
                f"allowed_login_methods={self.allowed_login_methods}, state='{self.state}')>")

    @validates('state')
    def validate_state(self, _, value):
        if value not in TENANT_USER_VALID_STATES:
            raise ValueError(f"Invalid state: {self.state}. Valid states are: {TENANT_USER_VALID_STATES}")
        return value

    @validates('allowed_login_methods')
    def validate_allowed_login_methods(self, _, value):
        if value is not None:
            for method in value:
                if method not in TENANT_USER_ALLOWED_LOGIN_METHODS:
                    raise ValueError(
                        f"Invalid login method: {method}. Valid methods are: {TENANT_USER_ALLOWED_LOGIN_METHODS}")
        return value
