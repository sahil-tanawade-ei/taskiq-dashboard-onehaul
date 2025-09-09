from datetime import datetime, timedelta, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, event
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, validates

from app.constants.enums.user_session_enums import DEFAULT_SESSION_EXPIRES_AT, UserSessionState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class UserSession(PrimaryDbBaseModel):
    __tablename__ = 'user_sessions'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)
    auth_mode = Column(String, nullable=False, index=True)
    user_agent = Column(JSONB, nullable=False)
    user_ip = Column(String, nullable=False)
    platform = Column(String, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    state = Column(String, default=UserSessionState.ACTIVE.value, nullable=False)
    city = Column(String, nullable=True)
    region = Column(String, nullable=True)
    country = Column(String, nullable=True)
    browser = Column(String, nullable=True)
    os = Column(String, nullable=True)
    device = Column(String, nullable=True)
    device_type = Column(String, nullable=True)
    is_totp_verified = Column(Boolean, default=False)
    user = relationship('User', back_populates='user_sessions')
    user_session_mappings = relationship(
        'UserSessionMapping', back_populates='user_session', cascade='all, delete-orphan'
    )

    def __repr__(self):
        return (f"<UserSession(id={self.id}, user_id={self.user_id}, auth_mode={self.auth_mode}, "
                f"user_agent={self.user_agent}, user_ip={self.user_ip}, platform={self.platform}, "
                f"state={self.state} expires_at={self.expires_at})>")

    @validates('state')
    def validate_state(self, _, state):
        if state not in UserSessionState._value2member_map_:
            raise AppValidationError(f"Invalid state: {state}")
        return state


@event.listens_for(UserSession, 'before_insert')
def set_default_expires_at(mapper, connection, target):
    if target.expires_at is None:
        target.expires_at = datetime.now(timezone.utc) + timedelta(seconds=DEFAULT_SESSION_EXPIRES_AT)
