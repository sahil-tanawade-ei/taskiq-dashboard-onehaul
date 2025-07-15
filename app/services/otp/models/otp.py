import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import UUID, Boolean, Column, DateTime, Integer, String, event

from app.core.config import settings
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.utils.otp_generator import generate_otp


class Otp(PrimaryDbBaseModel):
    __tablename__ = 'otps'

    id = Column(Integer, primary_key=True)
    contact_type = Column(String, nullable=False, index=True)
    contact_value = Column(String(100), nullable=False)
    otp_code = Column(String(20), nullable=False)
    purpose = Column(String, nullable=False, index=True)
    is_used = Column(Boolean, default=False, nullable=False, index=True)
    platform = Column(String, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    reference_id = Column(UUID, default=uuid.uuid4, nullable=False, index=True, unique=True)

    def __repr__(self):
        return (f"<Otp(id={self.id}, contact_type={self.contact_type}, contact_value='{self.contact_value}', "
                f"otp_code='{self.otp_code}', purpose='{self.purpose}', is_used={self.is_used}, "
                f"platform='{self.platform}', expires_at={self.expires_at})>")

    def is_expired(self) -> bool:
        return datetime.now(timezone.utc) > self.expires_at


@event.listens_for(Otp, 'before_insert')
def set_default_values(mapper, connection, target):
    if target.expires_at is None:
        target.expires_at = datetime.now(timezone.utc) + timedelta(minutes=50)
    if target.otp_code is None:
        if not settings.is_production:
            target.otp_code = "123456"
        else:
            target.otp_code = generate_otp()
