from sqlalchemy import Column, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship, validates

from app.constants.enums.organization_enums import OrganizationUserState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class OrganizationUser(PrimaryDbBaseModel):
    __tablename__ = "organization_users"

    id = Column(Integer, primary_key=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    organization_persona_id = Column(Integer, ForeignKey("organization_personas.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    state = Column(String, nullable=False, index=True)

    organization = relationship("Organization", back_populates="organization_users")
    organization_persona = relationship("OrganizationPersona", back_populates="organization_users")
    user = relationship("User")

    __table_args__ = (
        UniqueConstraint(
            'organization_id', 'user_id', 'organization_persona_id',
            name='uq_organization_persona_user_unique'
        ),
    )

    def __repr__(self):
        return (f"<OrganizationUser(id={self.id}, organization_id={self.organization_id}, "
                f"organization_persona_id={self.organization_persona_id}, user_id={self.user_id}, "
                f"state={self.state})>")

    @validates("state")
    def validate_state(self, _key, value):
        if value not in OrganizationUserState._value2member_map_:
            raise AppValidationError(f"Invalid state {value}")
        return value
