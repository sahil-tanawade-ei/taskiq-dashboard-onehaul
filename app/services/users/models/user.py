from sqlalchemy import Column, String
from sqlalchemy.orm import relationship, validates

from app.extensions.base_model_mixin import BaseModelMixin
from app.services.users.user_constants import USER_ACTIVE_STATE, USER_VALID_STATES


class User(BaseModelMixin):
    __tablename__ = 'users'

    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=True)
    mobile_number = Column(String(15), nullable=True)
    mobile_country_code = Column(String(5), nullable=True)
    state = Column(String, default=USER_ACTIVE_STATE, nullable=False, index=True)

    user_sessions = relationship('UserSession', back_populates='user', cascade='all, delete-orphan')

    def __repr__(self):
        return (f"<User(id={self.id}, name={self.name}, email={self.email}, state={self.state},"
                f" mobile_number={self.mobile_number}, mobile_country_code={self.mobile_country_code})>")

    @validates('state')
    def validate_state(self, _, value):

        if value not in USER_VALID_STATES:
            raise ValueError(f"Invalid state: {value}. Valid states: {USER_VALID_STATES}")
        return value
