from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, event
from sqlalchemy.orm import validates

from app.constants.enums.communication_enums import CommunicationFcmDeviceState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class CommunicationFcmDevice(PrimaryDbBaseModel):
    __tablename__ = 'communication_fcm_devices'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)
    user_session_id = Column(Integer, ForeignKey('user_sessions.id', ondelete='CASCADE'), index=True, nullable=False)
    platform_mode = Column(String, nullable=False)
    token = Column(String, nullable=False)
    state = Column(String, default=CommunicationFcmDeviceState.ACTIVE.value, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    def __repr__(self):
        return (
            f"<CommunicationFcmDevice(id={self.id}, user_id={self.user_id}, user_session_id={self.user_session_id}, "
            f"platform_mode={self.platform_mode}, token={self.token}, state={self.state}, created_at={self.created_at}, "
            f"updated_at={self.updated_at})>"
        )
    
    @validates('state')
    def validate_state(self, _, state):
        if state not in CommunicationFcmDeviceState._value2member_map_:
            raise AppValidationError(f"Invalid state: {state}")
        return state


@event.listens_for(CommunicationFcmDevice, 'before_update')
def update_timestamp(mapper, connection, target):
    target.updated_at = datetime.now(timezone.utc)
