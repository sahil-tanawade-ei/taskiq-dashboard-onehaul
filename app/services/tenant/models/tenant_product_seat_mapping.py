from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantProductSeatMapping(PrimaryDbBaseModel):
    __tablename__ = "tenant_product_seat_mappings"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)
    tenant_entity_branch_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_entity_branches.id"), nullable=True, index=True)
    tenant_product_seat_id: Mapped[int] = mapped_column(ForeignKey("tenant_product_seats.id"), nullable=False, index=True)
    state: Mapped[str] = mapped_column(nullable=False)
    # Relationships
    tenant: Mapped["Tenant"] = relationship(back_populates="product_seat_mappings")
    tenant_entity: Mapped["TenantEntity"] = relationship(back_populates="product_seat_mappings")
    tenant_entity_branch: Mapped["TenantEntityBranch"] = relationship(back_populates="product_seat_mappings")
    tenant_product_seat: Mapped["TenantProductSeat"] = relationship(back_populates="seat_mappings")

    def __repr__(self):
        return (f"<TenantProductSeatMapping(id={self.id}, tenant_id={self.tenant_id}, "
                f"tenant_entity_id={self.tenant_entity_id}, tenant_product_seat_id={self.tenant_product_seat_id})>")
