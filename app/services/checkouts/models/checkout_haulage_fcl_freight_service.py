from sqlalchemy import ForeignKey
from sqlalchemy.orm import mapped_column, Mapped, relationship, validates

from app.constants.enums.checkout_enums import CheckoutHaulageFclFreightServiceState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class CheckoutHaulageFclFreightService(PrimaryDbBaseModel):
    __tablename__ = 'checkout_haulage_fcl_freight_services'

    id: Mapped[int] = mapped_column(primary_key=True)
    checkout_id: Mapped[int] = mapped_column(ForeignKey("checkouts.id"), nullable=False, index=True)
    origin_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    destination_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("tenant_operators.id"), nullable=False, index=True)
    service_provider_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    is_primary: Mapped[bool] = mapped_column(nullable=False, default=False)
    state: Mapped[str] = mapped_column(nullable=False, index=True)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (
            f"<CheckoutHaulageFclFreightService(id={self.id}, checkout_id={self.checkout_id}, "
            f"origin_location_id={self.origin_location_id}, destination_location_id={self.destination_location_id}, "
            f"operator_id={self.operator_id}, is_primary={self.is_primary}, state='{self.state}')>"
        )

    # ============================= Relationships ============================= #

    checkout = relationship("Checkout", lazy="selectin")
    origin_location = relationship("TenantLocation", foreign_keys=[origin_location_id], lazy="selectin")
    destination_location = relationship("TenantLocation", foreign_keys=[destination_location_id], lazy="selectin")
    operator = relationship("TenantOperator", lazy="selectin")
    service_provider = relationship("Organization", lazy="selectin")

    # =============================== Validations =============================== #

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        allowed_states = CheckoutHaulageFclFreightServiceState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state"})
        return value
