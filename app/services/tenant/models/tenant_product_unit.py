from sqlalchemy import ForeignKey, UniqueConstraint, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantProductUnit(PrimaryDbBaseModel):
    __tablename__ = "tenant_product_units"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)
    tenant_product_seat_id: Mapped[int] = mapped_column(ForeignKey("tenant_product_seats.id"), nullable=False,
                                                        index=False)
    tenant_product_seat_mapping_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_product_seat_mappings.id"),
                                                                       nullable=True, index=False)
    name: Mapped[str] = mapped_column(String, nullable=True)
    tenant_entity_branch_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_entity_branches.id"), nullable=True,
                                                                index=True)
    state: Mapped[str] = mapped_column(nullable=False)
    # Relationships
    tenant: Mapped["Tenant"] = relationship(back_populates="product_units")
    tenant_entity: Mapped["TenantEntity"] = relationship(back_populates="product_units")
    tenant_entity_branch: Mapped["TenantEntityBranch"] = relationship(back_populates="product_units")
    tenant_product_seat: Mapped["TenantProductSeat"] = relationship()
    tenant_product_seat_mapping: Mapped["TenantProductSeatMapping"] = relationship()

    def __repr__(self):
        return (f"<TenantProductUnit(id={self.id}, tenant_id={self.tenant_id}, "
                f"tenant_entity_id={self.tenant_entity_id}, tenant_product_seat_id={self.tenant_product_seat_id})>")
