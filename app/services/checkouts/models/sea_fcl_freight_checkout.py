import datetime

from sqlalchemy import Integer, ForeignKey, Date, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.checkout_enums import SeaFclFreightCheckoutState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SeaFclFreightCheckout(PrimaryDbBaseModel):
    __tablename__ = 'sea_fcl_freight_checkouts'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    checkout_id: Mapped[int] = mapped_column(Integer, ForeignKey('checkouts.id'), nullable=False, index=True)
    preferred_sailing_date: Mapped[datetime.date] = mapped_column(Date, nullable=True)
    remarks: Mapped[str] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (f"<SeaFclFreightCheckout(id={self.id}, checkout_id={self.checkout_id}, "
                f"preferred_sailing_date={self.preferred_sailing_date}, state={self.state})>")

    # ============================= Relationships ============================= #
    checkout = relationship("Checkout", lazy="selectin")
    container_commodity_mappings = relationship(
        "CheckoutSeaFclFreightServiceCommodity", back_populates="sea_fcl_freight_checkout", lazy="selectin"
    )

    # ============================= Validations ============================= #

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        allowed_states = SeaFclFreightCheckoutState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state value."})
        return value
