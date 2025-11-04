from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.rms_enums import (
    RateDetailSessionDataFormat,
    RateDetailSessionSessionType,
    RateDetailSessionState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class RateDetailSession(PrimaryDbBaseModel):
    __tablename__ = "rate_detail_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    rate_detail_id: Mapped[int] = mapped_column(ForeignKey("rate_details.id"), nullable=False, index=True)
    session_type: Mapped[str] = mapped_column(nullable=False, index=True)
    state: Mapped[str] = mapped_column(nullable=True, index=True)
    data_format: Mapped[str] = mapped_column(nullable=False)
    content: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    stats: Mapped[dict] = mapped_column(JSONB, nullable=True, default=dict)
    is_validated: Mapped[bool] = mapped_column(nullable=True, default=False)

    # ========== Relationships ==========

    rate_detail: Mapped["RateDetail"] = relationship("RateDetail", back_populates="rate_detail_sessions", foreign_keys=[rate_detail_id])

    def __repr__(self):
        return (
            f"<RateDetailSession id={self.id} rate_detail_id={self.rate_detail_id}"
            f" session_type={self.session_type}>"
        )

    @validates('session_type')
    def validate_session_type(self, key, value):
        allowed_types = RateDetailSessionSessionType._value2member_map_
        if value not in allowed_types:
            raise AppValidationError(details={"session_type": "Invalid session type"})
        return value

    @validates('data_format')
    def validate_data_format(self, key, value):
        allowed_formats = RateDetailSessionDataFormat._value2member_map_
        if value not in allowed_formats:
            raise AppValidationError(details={"data_format": "Invalid data format"})
        return value

    @validates('state')
    def validate_state(self, key, value):
        allowed_states = RateDetailSessionState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state"})
        return value
