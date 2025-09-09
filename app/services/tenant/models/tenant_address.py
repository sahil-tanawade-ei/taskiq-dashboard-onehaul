from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantAddress(PrimaryDbBaseModel):
    __tablename__ = "tenant_addresses"

    id: Mapped[int] = mapped_column(primary_key=True)
    primary_address_line: Mapped[str] = mapped_column(String, nullable=False)
    secondary_address_line: Mapped[str | None] = mapped_column(String, nullable=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    postal_code: Mapped[str | None] = mapped_column(String, nullable=True)
    postal_code_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)

    # Relationships
    country: Mapped["TenantLocation"] = relationship(foreign_keys=[country_id])
    postal_code_location: Mapped["TenantLocation"] = relationship(foreign_keys=[postal_code_id])

    # Back reference from mapping table
    address_mappings: Mapped[list["TenantAddressMapping"]] = relationship(back_populates="address", cascade="all, delete-orphan")

    def __repr__(self):
        return (f"<TenantAddress(id={self.id}, primary_address_line='{self.primary_address_line}', "
                f"country_id={self.country_id}, postal_code='{self.postal_code}')>")
