import uuid

from sqlalchemy import UUID, Column, Integer, String
from sqlalchemy.orm import relationship, validates

from app.constants.enums.user_enums import UserState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.users.models.user_session import UserSession


class User(PrimaryDbBaseModel):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    alternate_email = Column(String(120), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=True)
    primary_mobile_number = Column(String(15), nullable=True)
    primary_mobile_country_code = Column(String(5), nullable=True)
    alternate_mobile_number = Column(String(15), nullable=True)
    alternate_mobile_country_code = Column(String(5), nullable=True)
    oh_user_id = Column(Integer, unique=True, nullable=True)
    state = Column(String, default=UserState.ACTIVE.value, nullable=False, index=True)
    reference_id = Column(UUID, default=uuid.uuid4, nullable=True, index=True, unique=True)
    profile_image_url = Column(String, nullable=True)
    user_sessions = relationship(UserSession, back_populates='user', cascade='all, delete-orphan')
    user_tokens = relationship("UserToken", back_populates='user', cascade='all, delete-orphan')

    def __repr__(self):
        return (f"<User(id={self.id}, name={self.name}, email={self.email}, state={self.state}, "
                f"primary_mobile_number={self.primary_mobile_number}, primary_mobile_country_code={self.primary_mobile_country_code}, "
                f"oh_user_id={self.oh_user_id}, reference_id={self.reference_id})>")

    @validates('state')
    def validate_state(self, _, value):
        if value not in UserState._value2member_map_:
            raise AppValidationError(f"Invalid state: {value}.")
        return value
