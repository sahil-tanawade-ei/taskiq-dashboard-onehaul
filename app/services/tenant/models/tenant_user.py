from sqlalchemy import Column, String, Integer, ForeignKey, Index, Boolean
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from app.constants.enums.tenant_enums import TenantState, TenantUserOnboardingState
from app.extensions.base_model_mixin import BaseModelMixin


class TenantUser(BaseModelMixin):
    __tablename__ = 'tenant_users'

    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    oh_tenant_user_id = Column(Integer, unique=True, nullable=True)
    state = Column(String, default=TenantState.ACTIVE.value, nullable=False, index=True)
    allowed_login_methods = Column(ARRAY(String), default=[])
    allowed_platform_modes = Column(ARRAY(String), default=[])
    onboarding_state = Column(String, default=TenantUserOnboardingState.COMPLETED.value, nullable=False, index=True)
    employment_entity_id = Column(Integer, ForeignKey("tenant_entities.id"), nullable=False, index=True)
    # location_id = Column(Integer, ForeignKey("locations.id"), nullable=False, index=True) #todo later
    is_exclusive = Column(Boolean, default='false', nullable=False, index=True)
    is_blocked = Column(Boolean, default='false', nullable=False, index=True)

    tenant = relationship('Tenant', back_populates='tenant_users')

    __table_args__ = (
        Index('ix_tenant_users_allowed_login_methods_gin', 'allowed_login_methods', postgresql_using='gin'),
        Index('ix_tenant_users_allowed_platform_modes_gin', 'allowed_platform_modes', postgresql_using='gin')
    )

    def __repr__(self):
        return (f"<TenantUser(id={self.id}, tenant_id={self.tenant_id}, user_id={self.user_id}, "
                f"oh_tenant_user_id={self.oh_tenant_user_id}, allowed_login_methods={self.allowed_login_methods})>")
