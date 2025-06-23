from sqlalchemy import Column, String
from sqlalchemy.orm import relationship, validates

from app.extensions.base_model_mixin import BaseModelMixin
from app.services.tenants.tenant_constants import TENANT_PENDING_STATE, TENANT_VALID_STATES


class Tenant(BaseModelMixin):
    __tablename__ = 'tenants'

    tenant_name = Column(String(100), nullable=False)
    primary_entity = Column(String(100), nullable=False)
    domain = Column(String(120), nullable=False)
    subdomain = Column(String(120), nullable=False, unique=True)
    logo_url = Column(String, nullable=True)
    state = Column(String(50), default=TENANT_PENDING_STATE, nullable=False, index=True)

    tenant_users = relationship('TenantUser', back_populates='tenant', cascade='all')

    def __repr__(self):
        return f"<Tenant(id={self.id}, tenant_name='{self.tenant_name}', primary_entity='{self.primary_entity}', subdomain='{self.subdomain}', logo_url='{self.logo_url}', state='{self.state}')>"

    def is_active(self):
        return self.state == TENANT_VALID_STATES

    def website_url(self):
        return f"https://{self.subdomain}.{self.domain}"

    @validates('state')
    def validate_state(self, _, value):
        if value not in TENANT_VALID_STATES:
            raise ValueError(f"Invalid state: {self.state}. Valid states are: {TENANT_VALID_STATES}")
        return value
