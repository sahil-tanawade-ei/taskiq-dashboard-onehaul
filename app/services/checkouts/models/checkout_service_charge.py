from sqlalchemy import ForeignKey, String, Integer, Float, and_, Boolean
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates, foreign
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutServiceChargeState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode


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
    buy_price: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    base_margin: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    base_margin_currency: Mapped[str] = mapped_column(String, nullable=True)
    general_margin: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    general_margin_currency: Mapped[str] = mapped_column(String, nullable=True)
    unit_price_pre_demand: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    demand_margin: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    demand_margin_currency: Mapped[str] = mapped_column(String, nullable=True)
    is_deletable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (f"<CheckoutServiceCharge id={self.id} checkout_id={self.checkout_id} charge_code={self.charge_code}"
                f" buy_price={self.buy_price} currency={self.currency} state={self.state}>")

    # ============================= Relationships ============================= #

    checkout = relationship("Checkout", lazy="selectin")
    charge_detail: Mapped["TenantChargeCode"] = relationship(
        "TenantChargeCode",
        primaryjoin=and_(
            foreign(charge_code) == TenantChargeCode.code
        ),
        lazy="selectin",
        uselist=False,
    )

    # ================================ Validations =============================== #

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        allowed_states = CheckoutServiceChargeState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state"})

        if self.is_deletable is False and value == CheckoutServiceChargeState.INACTIVE.value:
            raise AppValidationError(
                details={"state": "This charge is mandatory and cannot be deactivated or deleted."}
            )

        return value

    @validates("service_type")
    def validate_service_type(self, key: str, value: str) -> str:
        if value is not None:
            allowed_service_types = {service_type.value for service_type in ServiceType}
            if value not in allowed_service_types:
                raise AppValidationError(details={"service_type": "Invalid service type"})
        return value

    @validates("currency")
    def validate_currency(self, key: str, value: str) -> str:
        if not value or len(value) != 3:
            raise AppValidationError(details={"currency": "Currency must be a valid 3-letter code"})
        return value.upper()
