
from sqlalchemy import Column, Integer, ForeignKey, Boolean, Enum

from app.extensions.base_model_mixin import PrimaryDbBaseModel


from app.constants.enums.organization_enums import PersonaType


class OrganizationPersona(PrimaryDbBaseModel):
    __tablename__ = "organization_personas"
    id = Column(Integer, primary_key=True, autoincrement=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    persona_type = Column(Enum(PersonaType), nullable=True)
    state = Column(Boolean, default=True)

