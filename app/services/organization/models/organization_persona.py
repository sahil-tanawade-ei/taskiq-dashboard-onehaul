from sqlalchemy import Column, Integer, ForeignKey, Boolean, Enum, String, UniqueConstraint
from sqlalchemy.orm import relationship, validates

from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel

from app.constants.enums.organization_enums import OrganizationPersonaState, OrganizationPersonaType


class OrganizationPersona(PrimaryDbBaseModel):
    __tablename__ = "organization_personas"

    id = Column(Integer, primary_key=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    persona_type = Column(String, nullable=False, index=True)
    state = Column(String, nullable=False, index=True)

    organization = relationship("Organization", back_populates="organization_personas")
    organization_users = relationship("OrganizationUser", back_populates="organization_personas")

    __table_args__ = (
        UniqueConstraint('organization_id', 'persona_type', name='uq_organization_persona_unique'),
    )

    def __repr__(self):
        return (f"<OrganizationPersona(id={self.id}, organization_id={self.organization_id}, "
                f"persona_type={self.persona_type}, state={self.state})>")

    @validates("persona_type")
    def validate_persona_type(self, _key, value):
        if value not in OrganizationPersonaType._value2member_map_:
            raise AppValidationError(f"Invalid persona type {value}")
        return value

    @validates("state")
    def validate_state(self, _key, value):
        if value not in OrganizationPersonaState._value2member_map_:
            raise AppValidationError(f"Invalid state {value}")
        return value
