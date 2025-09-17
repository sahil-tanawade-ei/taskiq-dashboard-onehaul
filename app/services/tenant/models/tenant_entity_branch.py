from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantEntityBranch(PrimaryDbBaseModel):
    __tablename__ = "tenant_entity_branches"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(nullable=False)
    short_name: Mapped[str] = mapped_column(nullable=True)
    country_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    is_auto_created: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    state: Mapped[str] = mapped_column(String, nullable=False)

    # Relationships

    tenant_entity = relationship("TenantEntity", back_populates="branches")
    tenant = relationship("Tenant", back_populates="branches")
    country = relationship("TenantLocation", foreign_keys=[country_id])
    product_units = relationship("TenantProductUnit", back_populates="tenant_entity_branch",
                                 cascade="all, delete-orphan")
    product_seat_mappings = relationship("TenantProductSeatMapping", back_populates="tenant_entity_branch",
                                         cascade="all, delete-orphan")
    address_mappings = relationship("TenantAddressMapping", back_populates="branch", cascade="all, delete-orphan")
    tenant_user_functional_mappings = relationship("TenantUserFunctionalMapping", back_populates="tenant_entity_branch")

    def __repr__(self):
        return (f"<TenantEntityBranch(id={self.id}, tenant_id={self.tenant_id}, "
                f"tenant_entity_id={self.tenant_entity_id}, name='{self.name}', "
                f"is_auto_created={self.is_auto_created})>")
