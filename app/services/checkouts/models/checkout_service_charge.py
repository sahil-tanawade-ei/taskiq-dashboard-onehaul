from sqlalchemy import ForeignKey, String, Integer, Float, and_
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates, foreign
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutServiceChargeState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.checkouts.models.checkout_sea_fcl_freight_service import CheckoutSeaFclFreightService


class CheckoutServiceCharge(PrimaryDbBaseModel):
    __tablename__ = 'checkout_service_charges'

    id: Mapped[int] = mapped_column(primary_key=True)
    checkout_id: Mapped[int] = mapped_column(ForeignKey("checkouts.id"), nullable=False, index=True)
    service_type: Mapped[str] = mapped_column(String, nullable=True, index=True)
    service_id: Mapped[int] = mapped_column(Integer, nullable=True, index=True)
    charge_code: Mapped[str] = mapped_column(String, nullable=False, index=True)
    includes_charge_codes: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False, default=[])
    currency: Mapped[str] = mapped_column(String, nullable=False, index=True)
    unit: Mapped[str] = mapped_column(String, nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (
            f"<CheckoutServiceCharge(id={self.id}, checkout_id={self.checkout_id}, "
            f"service_type='{self.service_type}', service_id={self.service_id}, "
            f"charge_code='{self.charge_code}', currency='{self.currency}', "
            f"value={self.value}, state='{self.state}')>"
        )

    # ============================= Relationships ============================= #

    checkout = relationship("Checkout", lazy="selectin")
    sea_fcl_freight_service = relationship(
        "CheckoutSeaFclFreightService",
        primaryjoin=lambda: and_(
            foreign(CheckoutServiceCharge.service_id) == CheckoutSeaFclFreightService.id,
            CheckoutServiceCharge.service_type == ServiceType.SEA_FCL_FREIGHT.value,
        ),
        viewonly=True
    )

    # ================================ Validations =============================== #

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        allowed_states = CheckoutServiceChargeState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state"})
        return value
