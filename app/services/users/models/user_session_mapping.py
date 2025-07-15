from sqlalchemy import Column, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship, validates
from sqlalchemy.sql.sqltypes import String

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.user_session_enums import UserSessionMappingState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class UserSessionMapping(PrimaryDbBaseModel):
    __tablename__ = 'user_session_mappings'

    id = Column(Integer, primary_key=True)
    user_session_id = Column(Integer, ForeignKey('user_sessions.id', ondelete='CASCADE'), index=True, nullable=False)
    platform_mode = Column(String, nullable=False)
    tenant_entity_id = Column(Integer, ForeignKey('tenant_entities.id', ondelete='CASCADE'), index=True, nullable=True)
    state = Column(String, default=UserSessionMappingState.ACTIVE.value, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            'user_session_id', 'platform_mode', 'tenant_entity_id', 'state',
            name='uq_user_session_mappings_composite'
        ),
    )

    user_session = relationship('UserSession', back_populates='user_session_mappings')
    tenant_entity = relationship('TenantEntity')

    def __repr__(self):
        return (f"<UserSessionMapping(id={self.id}, user_session_id={self.user_session_id}, "
                f"platform_mode='{self.platform_mode}', tenant_entity_id={self.tenant_entity_id}, "
                f"state='{self.state}')>")

    def is_active(self):
        return self.state == UserSessionMappingState.ACTIVE.value

    def is_inactive(self):
        return self.state == UserSessionMappingState.INACTIVE.value

    @validates('state')
    def validate_state(self, _, state):
        if state not in UserSessionMappingState._value2member_map_:
            raise AppValidationError(f"Invalid state: {state}")
        return state

    @validates('platform_mode')
    def validate_platform_mode(self, _, platform_mode):
        if platform_mode not in PlatformModes._value2member_map_:
            raise AppValidationError("Platform mode cannot be empty")
        return platform_mode
