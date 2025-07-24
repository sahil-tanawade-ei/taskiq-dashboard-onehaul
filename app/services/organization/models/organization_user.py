
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship, validates
from utility_app.constants.enums.location_enums import LocationType, LocationFacilityType

from app.extensions.base_model_mixin import PrimaryDbBaseModel




class OrganizationUser(PrimaryDbBaseModel):
    __tablename__ = "organization_users"
    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    organization_persona_id = Column(Integer, ForeignKey("organization_personas.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    state = Column(Boolean, default=True)

    organization = relationship("Organization", back_populates="organization_users")

    organization_persona = relationship("OrganizationPersona", back_populates="organization_users")

    user = relationship("User")