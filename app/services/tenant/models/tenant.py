from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship, validates

from app.constants.enums.tenant_enums import TenantState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class Tenant(PrimaryDbBaseModel):
    __tablename__ = 'tenants'

    id = Column(Integer, primary_key=True)
    tenant_name = Column(String(100), nullable=False)
    domain = Column(String(120), nullable=False)
    subdomain = Column(String(120), nullable=False, unique=True)
    logo_url = Column(String, nullable=True)
    state = Column(String(50), default=TenantState.ACTIVE.value, nullable=False, index=True)
    oh_tenant_id = Column(Integer, unique=True, nullable=True)

    entity_alias_name = Column(String, nullable=True)
    branch_alias_name = Column(String, nullable=True)
    product_unit_alias_name = Column(String, nullable=True)

    tenant_users = relationship(
        'TenantUser', back_populates='tenant', cascade='all, delete-orphan'
    )

    tenant_entities = relationship(
        'TenantEntity', back_populates='tenant', cascade='all, delete-orphan'
    )
    branches = relationship(
        'TenantEntityBranch', back_populates='tenant', cascade='all, delete-orphan'
    )

    tenant_preferences = relationship(
        "TenantPreference", back_populates="tenant", cascade="all, delete-orphan"
    )

    auth_settings = relationship(
        "TenantUserAuthSetting", back_populates="tenant", cascade="all, delete-orphan"
    )

    tenant_user_functional_mappings = relationship('TenantUserFunctionalMapping', back_populates='tenant')


    product_seat_mappings = relationship(
        "TenantProductSeatMapping", back_populates="tenant", cascade="all, delete-orphan"
    )


    product_units = relationship(
        "TenantProductUnit", back_populates="tenant", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (
            f"<Tenant(id={self.id}, tenant_name='{self.tenant_name}', subdomain='{self.subdomain}',"
            f" logo_url='{self.logo_url}', state='{self.state}')>"
        )

    def is_active(self):
        return self.state == TenantState.ACTIVE.value

    def website_url(self):
        return f"https://{self.subdomain}.{self.domain}"

    @validates('state')
    def validate_state(self, _, value):
        if value not in TenantState._value2member_map_:
            raise AppValidationError(f"Invalid state: {self.state}")
        return value
