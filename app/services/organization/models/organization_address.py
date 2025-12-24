from sqlalchemy import ARRAY, Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.constants.enums.organization_enums import OrganizationAddressState


class OrganizationAddress(PrimaryDbBaseModel):
    __tablename__ = "organization_addresses"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_persona_id: Mapped[int] = mapped_column(
        ForeignKey("organization_personas.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    address_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    is_sez: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    tax_number: Mapped[str] = mapped_column(String, nullable=False, index=True)
    address_line_1: Mapped[str] = mapped_column(String, nullable=False)
    address_line_2: Mapped[str | None] = mapped_column(String, nullable=True)
    city_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    address_state_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    postal_code_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)
    state: Mapped[str] = mapped_column(
        String, default=OrganizationAddressState.ACTIVE.value, nullable=False, index=True
    )

    organization_persona: Mapped["OrganizationPersona"] = relationship("OrganizationPersona")
    city: Mapped["TenantLocation"] = relationship("TenantLocation", foreign_keys=[city_id])
    address_state: Mapped["TenantLocation"] = relationship("TenantLocation", foreign_keys=[address_state_id])
    country: Mapped["TenantLocation"] = relationship("TenantLocation", foreign_keys=[country_id])
    postal_code: Mapped["TenantLocation"] = relationship("TenantLocation", foreign_keys=[postal_code_id])

    def __repr__(self) -> str:
        return (
            f"<OrganizationAddress(id={self.id}, organization_persona_id={self.organization_persona_id}, "
            f"name={self.name}, address_type={self.address_type}, is_sez={self.is_sez}, tax_number={self.tax_number}, "
            f"address_line_1={self.address_line_1}, address_line_2={self.address_line_2}, city={self.city}, "
            f"address_state={self.address_state}, country={self.country}, postal_code={self.postal_code}, "
            f"state={self.state}, tags={self.tags})>"
        )
