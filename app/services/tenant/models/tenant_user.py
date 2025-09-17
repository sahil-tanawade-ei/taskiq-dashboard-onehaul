from sqlalchemy import Boolean, Column, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship, validates

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import (
    TenantUserLoginMethods,
    TenantUserOnboardingState,
    TenantUserState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantUser(PrimaryDbBaseModel):
    __tablename__ = 'tenant_users'

    # ========== Columns =========
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    oh_tenant_user_id = Column(Integer, unique=True, nullable=True)
    state = Column(String, default=TenantUserState.ACTIVE.value, nullable=False, index=True)
    allowed_login_methods = Column(ARRAY(String), default=[])
    allowed_platform_modes = Column(ARRAY(String), default=[])
    onboarding_state = Column(String, default=TenantUserOnboardingState.PENDING.value, nullable=False, index=True)
    employment_entity_id = Column(Integer, ForeignKey("tenant_entities.id"), nullable=False, index=True)
    # location_id = Column(Integer, ForeignKey("locations.id"), nullable=False, index=True) #todo later
    is_exclusive = Column(Boolean, default=False, nullable=False, index=True)
    exclusive_entity_id = Column(Integer, ForeignKey("tenant_entities.id"), nullable=True, index=True)
    is_blocked = Column(Boolean, default=False, nullable=False, index=True)
    reporting_manager_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)


    # ========== Relationships ==========
    tenant = relationship('Tenant', back_populates='tenant_users')
    user = relationship('User', foreign_keys='TenantUser.user_id')
    reporting_manager = relationship('User', foreign_keys='TenantUser.reporting_manager_id')
    employment_entity = relationship('TenantEntity', foreign_keys='TenantUser.employment_entity_id')
    exclusive_entity = relationship('TenantEntity', foreign_keys='TenantUser.exclusive_entity_id')
    tenant_user_functional_mappings = relationship('TenantUserFunctionalMapping', back_populates='tenant_user')
    tenant_user_preferences = relationship('TenantUserPreference', back_populates='tenant_user')
    auth_settings = relationship('TenantUserAuthSetting', back_populates='tenant_user')

    # =========== Indexes ===============

    __table_args__ = (
        Index('ix_tenant_users_allowed_login_methods_gin', 'allowed_login_methods', postgresql_using='gin'),
        Index('ix_tenant_users_allowed_platform_modes_gin', 'allowed_platform_modes', postgresql_using='gin')
    )

    def __repr__(self):
        return (f"<TenantUser(id={self.id}, tenant_id={self.tenant_id}, user_id={self.user_id}, "
                f"oh_tenant_user_id={self.oh_tenant_user_id}, allowed_login_methods={self.allowed_login_methods})>")

    def is_active(self):
        return self.state == TenantUserState.ACTIVE.value

    def is_inactive(self):
        return self.state == TenantUserState.INACTIVE.value

    def can_login(self):
        return self.state == TenantUserState.ACTIVE.value and not self.is_blocked

    # ============ Validations ===========

    @validates('state')
    def validate_state(self, key, value):
        if value not in TenantUserState._value2member_map_:
            raise AppValidationError(f"Invalid state: {value}")
        return value

    @validates('onboarding_state')
    def validate_onboarding_state(self, key, value):
        if value not in TenantUserOnboardingState._value2member_map_:
            raise AppValidationError(f"Invalid onboarding state: {value}")
        return value

    @validates('allowed_login_methods')
    def validate_allowed_login_methods(self, key, value):
        if not isinstance(value, list):
            raise AppValidationError("allowed_login_methods must be a list")
        for method in value:
            if method not in TenantUserLoginMethods._value2member_map_:
                raise AppValidationError(f"Invalid login method: {method}")
        return value

    @validates('allowed_platform_modes')
    def validate_allowed_platform_modes(self, key, value):
        if not isinstance(value, list):
            raise AppValidationError("allowed_platform_modes must be a list")
        for mode in value:
            if mode not in PlatformModes._value2member_map_:
                raise AppValidationError(f"Invalid platform mode: {mode}")
        return value
