
from sqlalchemy import Column, Integer, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from app.extensions.base_model_mixin import PrimaryDbBaseModel


from app.constants.enums.organization_enums import PersonaType


class OrganizationPersona(PrimaryDbBaseModel):
    __tablename__ = "organization_personas"
    id = Column(Integer, primary_key=True, autoincrement=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    persona_type = Column(Enum(PersonaType, name="personatype", create_type=False), nullable=True)
    state = Column(Boolean, default=True)

    organization = relationship("Organization", back_populates="organization_persona")

    organization_users = relationship("OrganizationUser", back_populates="organization_persona")


