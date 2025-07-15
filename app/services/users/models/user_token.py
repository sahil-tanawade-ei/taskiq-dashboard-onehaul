import uuid
from datetime import datetime, timezone

from sqlalchemy import UUID, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship, validates

from app.constants.enums.user_token_enums import UserTokenState, UserTokenType
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class UserToken(PrimaryDbBaseModel):
    __tablename__ = "user_tokens"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_type = Column(String, nullable=False, index=True)
    state = Column(String, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    reference_id = Column(UUID, default=uuid.uuid4, nullable=False, index=True, unique=True)

    user = relationship("User", back_populates="user_tokens")

    def __repr__(self):
        return (f"<UserToken(id={self.id}, user_id={self.user_id}, token_type='{self.token_type}', "
                f"state='{self.state}', expires_at={self.expires_at})>")

    def is_expired(self) -> bool:
        return datetime.now(timezone.utc) > self.expires_at

    def is_used(self) -> bool:
        return self.state == UserTokenState.USED.value

    @validates("token_type")
    def validate_token_type(self, _, value):
        if value not in UserTokenType._value2member_map_:
            raise AppValidationError(f"Invalid token type: {value}")
        return value

    @validates("state")
    def validate_state(self, _, value):
        if value not in UserTokenState._value2member_map_:
            raise AppValidationError(f"Invalid state: {value}")
        return value
