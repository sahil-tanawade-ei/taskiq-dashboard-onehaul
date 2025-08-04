from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship, validates

from app.constants.enums.organization_enums import OrganizationState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class Organization(PrimaryDbBaseModel):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True)
    legal_name = Column(String, nullable=False)
    trade_name = Column(String, nullable=False)
    country_id = Column(Integer, ForeignKey('tenant_locations.id'), nullable=False, index=True)
    state = Column(String, default=OrganizationState.ACTIVE.value, nullable=True, index=True)

    country = relationship('TenantLocation')
    organization_users = relationship("OrganizationUser", back_populates="organization")
    organization_personas = relationship("OrganizationPersona", back_populates="organization")

    def __repr__(self):
        return (f"<Organization(id={self.id}, legal_name={self.legal_name},"
                f" trade_name={self.trade_name}, country_id={self.country_id}, state={self.state})>")

    @validates("state")
    def validate_state(self, key, value):
        if value not in OrganizationState._value2member_map_:
            raise ValueError(f"Invalid state: {value}.")
        return value
