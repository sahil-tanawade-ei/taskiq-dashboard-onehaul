from sqlalchemy import ARRAY, Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.constants.enums.organization_enums import OrganizationAddressState
from app.constants.enums.organization_enums import OrganizationAddressType
from app.core.error_handler import AppValidationError


class OrganizationAddress(PrimaryDbBaseModel):
    __tablename__ = "organization_addresses"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_persona_id: Mapped[int] = mapped_column(
        ForeignKey("organization_personas.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    address_types: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False)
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
            f"name={self.name}, address_types={self.address_types}, is_sez={self.is_sez}, tax_number={self.tax_number}, "
            f"address_line_1={self.address_line_1}, address_line_2={self.address_line_2}, city={self.city}, "
            f"address_state={self.address_state}, country={self.country}, postal_code={self.postal_code}, "
            f"state={self.state}, tags={self.tags})>"
        )

    @validates("address_types")
    def validate_address_types(self, _key, value: list[str]) -> list[str]:
        if not value or len(value) == 0:
            raise AppValidationError("address_types must contain at least one address type")
        for addr_type in value:
            if addr_type not in OrganizationAddressType._value2member_map_:
                raise AppValidationError(f"Invalid address type {addr_type}")
        return value

    @validates("tax_number")
    def validate_tax_number(self, _key, value: str) -> str:
        if value is not None and value != "" and len(value) < 4:
            raise AppValidationError(f"Invalid tax number {value}")
        return value

