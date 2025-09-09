from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantEntityBranch(PrimaryDbBaseModel):
    __tablename__ = "tenant_entity_branches"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(nullable=False)
    nickname: Mapped[str] = mapped_column(nullable=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)

    tenant_entity = relationship("TenantEntity", back_populates="branches")
    tenant = relationship("Tenant", back_populates="entity_branches")
    country = relationship("TenantLocation")
    product_seat_mappings = relationship("TenantProductSeatMapping", back_populates="tenant_entity_branch", cascade="all, delete-orphan")
