
from sqlalchemy import Column, Integer, ForeignKey, Boolean, Enum, String
from sqlalchemy.orm import relationship, validates
from app.extensions.base_model_mixin import PrimaryDbBaseModel


from app.constants.enums.organization_enums import PersonaType


class OrganizationPersona(PrimaryDbBaseModel):
    __tablename__ = "organization_personas"
    id = Column(Integer, primary_key=True, autoincrement=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    persona_type = Column(String, nullable=True)
    state = Column(String)

    organization = relationship("Organization", back_populates="organization_persona")

    organization_users = relationship("OrganizationUser", back_populates="organization_persona")

    @validates("persona_type")
    def validate_persona_type(self, _key, value):
        if value is None:
            return value
        if value not in PersonaType._value2member_map_:
            raise ValueError(
                f"Invalid persona_type '{value}'. Must be one of {[e.value for e in PersonaType]}"
            )
        return value