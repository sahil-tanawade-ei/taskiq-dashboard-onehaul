
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.constants.enums.organization_enums import OrganizationState
from app.services.locations.models.tenant_location import TenantLocation
from app.extensions.base_model_mixin import PrimaryDbBaseModel



class Organization(PrimaryDbBaseModel):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    legal_name = Column(String, nullable=False)
    trade_name = Column(String, nullable=False)
    country_id = Column(Integer, ForeignKey('tenant_locations.id'), nullable=False)
    state = Column(String, default=OrganizationState.ACTIVE.value, nullable=True, index=True)

    country = relationship("app.services.tenant.models.tenant_location.TenantLocation", lazy="joined")

    organization_users = relationship("OrganizationUser", back_populates="organization")

    organization_persona = relationship("OrganizationPersona", back_populates="organization")




