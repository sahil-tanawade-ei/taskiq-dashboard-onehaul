from sqlalchemy import ForeignKey, Integer, String, and_, Boolean
from sqlalchemy.orm import Mapped, foreign, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import (
    CheckoutHaulageFclFreightServiceState,
    CheckoutServiceChargeState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge


class CheckoutHaulageFclFreightService(PrimaryDbBaseModel):
    __tablename__ = 'checkout_haulage_fcl_freight_services'

    id: Mapped[int] = mapped_column(primary_key=True)
    checkout_id: Mapped[int] = mapped_column(ForeignKey("checkouts.id"), nullable=False, index=True)
    origin_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    destination_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    container_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    container_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    container_size: Mapped[str] = mapped_column(String, nullable=False)
    operator_id: Mapped[int] = mapped_column(ForeignKey("tenant_operators.id"), nullable=False, index=True)
    service_provider_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    is_primary: Mapped[bool] = mapped_column(nullable=False, default=False)
    transportation_mode: Mapped[str | None] = mapped_column(String, nullable=True, index=False)
    transportation_leg: Mapped[int | None] = mapped_column(Integer, nullable=True, index=False)
    trip_type: Mapped[str | None] = mapped_column(String, nullable=True, index=False)
    primary_service_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    primary_service_type: Mapped[str | None] = mapped_column(String, nullable=True, index=False)
    applicability: Mapped[str | None] = mapped_column(String, nullable=True, index=False)
    included_in_primary_service: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    state: Mapped[str] = mapped_column(nullable=False, index=True)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (
            f"<CheckoutHaulageFclFreightService(id={self.id}, checkout_id={self.checkout_id}, "
            f"origin_location_id={self.origin_location_id}, destination_location_id={self.destination_location_id}, "
            f"operator_id={self.operator_id}, is_primary={self.is_primary}, state='{self.state}')>"
        )

    # ============================= Relationships ============================= #

    checkout = relationship("Checkout")
    origin_location = relationship("TenantLocation", foreign_keys=[origin_location_id])
    destination_location = relationship("TenantLocation", foreign_keys=[destination_location_id])
    operator = relationship("TenantOperator")
    service_provider = relationship("Organization")
    charges = relationship(
        "CheckoutServiceCharge",
        primaryjoin=lambda: and_(
            foreign(CheckoutServiceCharge.service_id)
            == CheckoutHaulageFclFreightService.id,
            CheckoutServiceCharge.service_type == ServiceType.HAULAGE_FREIGHT.value,
            CheckoutServiceCharge.state == CheckoutServiceChargeState.ACTIVE.value,
        ),
        viewonly=True,
        uselist=True,
    )

    # =============================== Validations =============================== #

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        allowed_states = CheckoutHaulageFclFreightServiceState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state"})
        return value
