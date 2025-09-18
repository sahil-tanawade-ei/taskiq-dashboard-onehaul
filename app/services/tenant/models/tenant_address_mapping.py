from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantAddressMapping(PrimaryDbBaseModel):
    __tablename__ = "tenant_address_mappings"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    tenant_entity_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_entities.id"), nullable=True, index=True)
    branch_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_entity_branches.id"), nullable=True, index=True)
    address_id: Mapped[int] = mapped_column(ForeignKey("tenant_addresses.id"), nullable=False, index=True)
    address_type: Mapped[str] = mapped_column(String, nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships

    tenant: Mapped["Tenant"] = relationship()
    tenant_entity: Mapped["TenantEntity"] = relationship()
    branch: Mapped["TenantEntityBranch"] = relationship()
    address: Mapped["TenantAddress"] = relationship(back_populates="address_mappings")

    def __repr__(self):
        return (f"<TenantAddressMapping(id={self.id}, tenant_id={self.tenant_id}, "
                f"tenant_entity_id={self.tenant_entity_id}, address_type='{self.address_type}', "
                f"is_primary={self.is_primary})>")
