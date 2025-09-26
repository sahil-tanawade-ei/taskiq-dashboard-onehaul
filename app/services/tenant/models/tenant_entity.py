from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.tenant_enums import TenantState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantEntity(PrimaryDbBaseModel):
    __tablename__ = "tenant_entities"
    __table_args__ = (
        UniqueConstraint('tenant_id', 'legal_name', name='uq_tenant_id_legal_name'),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    legal_name: Mapped[str] = mapped_column(String(100), nullable=False)
    short_name: Mapped[str] = mapped_column(String(50), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    country_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)

    state: Mapped[str] = mapped_column(
        String(50), default=TenantState.ACTIVE.value, nullable=False, index=True
    )
    country_of_registration: Mapped[str] = mapped_column(String(50), nullable=True)

    # Relationships

    tenant = relationship('Tenant', back_populates='tenant_entities')
    tenant_entity_users = relationship(
        'TenantEntityUser', back_populates='tenant_entity', cascade='all, delete-orphan'
    )
    tenant_user_functional_mappings = relationship('TenantUserFunctionalMapping', back_populates='tenant_entity')

    branches = relationship('TenantEntityBranch', back_populates='tenant_entity', cascade='all, delete-orphan')

    product_seat_mappings = relationship('TenantProductSeatMapping', back_populates='tenant_entity',
                                         cascade='all, delete-orphan')

    product_units = relationship('TenantProductUnit', back_populates='tenant_entity', cascade='all, delete-orphan')

    country = relationship('TenantLocation')

    def __repr__(self):
        return (f"<TenantEntity(id={self.id}, tenant_id={self.tenant_id}, legal_name='{self.legal_name}', "
                f"short_name='{self.short_name}', is_primary={self.is_primary}, state='{self.state}')>")

    @validates('state')
    def validate_state(self, _, value):
        if value not in TenantState._value2member_map_:
            raise AppValidationError(f"Invalid state: {self.state}")
        return value
