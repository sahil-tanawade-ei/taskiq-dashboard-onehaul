from sqlalchemy import ARRAY, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability

from app.constants.enums.charge_code_enums import ApplicableUnitTypes, TenantChargeCodeState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantChargeCode(PrimaryDbBaseModel):
    __tablename__ = "tenant_charge_codes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    code: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String, nullable=True)
    default_unit: Mapped[str] = mapped_column(String, nullable=False)
    applicable_units: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=True)
    calculation_detail: Mapped[str] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False)
    utility_charge_code_id: Mapped[int] = mapped_column(Integer, nullable=True, index=True)
    tags: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=True)
    default_currency: Mapped[str] = mapped_column(String, nullable=True)
    charge_category: Mapped[str] = mapped_column(String, nullable=True)
    alternate_short_codes: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=True)
    oh_tenant_id: Mapped[int] = mapped_column(Integer, nullable=False)
    tenant_entity_ids: Mapped[list[int]] = mapped_column(ARRAY(Integer), nullable=True)
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True)

    services: Mapped[list["TenantChargeCodeService"]] = relationship(
        "TenantChargeCodeService", back_populates="tenant_charge_code"
    )

    created_by: Mapped["User"] = relationship(
        "User", foreign_keys=[created_by_id]
    )

    def __repr__(self) -> str:
        return (
            f"<ChargeCode(id={self.id}, name='{self.name}', code='{self.code}', "
            f"default_unit='{self.default_unit}', "
            f"applicable_units={self.applicable_units}, "
            f"state='{self.state}')>,"
            f"created_by_id={self.created_by_id}"

        )

    @validates("default_unit")
    def validate_default_unit(self, key, value):
        if value not in ApplicableUnitTypes._value2member_map_:
            raise ValueError("Invalid default unit")
        return value

    @validates("applicable_units")
    def validate_applicable_units(self, key, value):
        valid_units = ApplicableUnitTypes._value2member_map_

        if not all(unit in valid_units for unit in value):
            raise AppValidationError("Invalid applicable unit(s) ")
        return value

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantChargeCodeState._value2member_map_:
            raise AppValidationError("Invalid state value")
        return value

    @validates("applied_at")
    def validate_applied_at(self, key, value):
        if value not in ChargeCodeApplicability._value2member_map_:
            raise AppValidationError("Invalid applicability value")
        return value
